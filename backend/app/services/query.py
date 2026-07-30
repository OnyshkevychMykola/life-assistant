"""Vector search + LLM synthesis for answering user queries."""
from openai import OpenAI
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.config import settings
from app.models.situation import Situation
from app.models.profile import ProfileContext
from app.services.embedding import embed_text

_client = OpenAI(api_key=settings.openai_api_key)

SYNTHESIS_PROMPT = """Ти — мудрий помічник, який допомагає парі приймати рішення на основі їхнього минулого досвіду.
{profile_section}
Питання/ситуація користувача:
{query}

Схожі минулі ситуації з бази знань:
{situations_block}

На основі цього минулого досвіду:
1. Коротко підсумуй схожі ситуації та їх результати
2. Вкажи дату кожної схожої ситуації
3. Надай конкретну пораду для поточної ситуації — враховуй особисті характеристики, якщо вони стосуються ситуації

Відповідай українською мовою. Будь конкретним і практичним."""


def search_similar(db: Session, query: str, top_k: int = 5) -> list[Situation]:
    query_embedding = embed_text(query)
    embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"

    results = db.execute(
        text(
            """
            SELECT id FROM situations
            WHERE status = 'active'
            ORDER BY embedding <=> CAST(:embedding AS vector)
            LIMIT :k
            """
        ),
        {"embedding": embedding_str, "k": top_k},
    ).fetchall()

    if not results:
        return []

    ids = [row[0] for row in results]
    situations = db.query(Situation).filter(Situation.id.in_(ids)).all()
    id_order = {str(sid): i for i, sid in enumerate(ids)}
    return sorted(situations, key=lambda s: id_order.get(str(s.id), 999))


def format_situation_block(situations: list[Situation]) -> str:
    blocks = []
    for i, s in enumerate(situations, 1):
        parts = [f"[{i}] Дата: {s.date.strftime('%d.%m.%Y')}"]
        if s.title:
            parts.append(f"Назва: {s.title}")
        parts.append(f"Ситуація: {s.situation}")
        if s.context:
            parts.append(f"Контекст: {s.context}")
        if s.decision:
            parts.append(f"Рішення: {s.decision}")
        if s.outcome:
            parts.append(f"Результат: {s.outcome}")
        blocks.append("\n".join(parts))
    return "\n\n---\n\n".join(blocks)


def _get_profile_section(db: Session) -> str:
    record = db.query(ProfileContext).filter_by(key="main").first()
    if record and record.content.strip():
        return f"\nІнформація про користувачів:\n{record.content.strip()}\n\n"
    return "\n"


def answer_query(db: Session, query: str, top_k: int = 5) -> dict:
    similar = search_similar(db, query, top_k)

    if not similar:
        return {
            "answer": "В базі знань ще немає схожих ситуацій. Додайте більше записів!",
            "situations": [],
        }

    situations_block = format_situation_block(similar)
    profile_section = _get_profile_section(db)
    prompt = SYNTHESIS_PROMPT.format(
        query=query, situations_block=situations_block, profile_section=profile_section
    )

    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )
    answer = response.choices[0].message.content.strip()

    return {
        "answer": answer,
        "situations": [
            {
                "id": str(s.id),
                "date": s.date.isoformat(),
                "title": s.title,
                "situation": s.situation,
                "decision": s.decision,
                "outcome": s.outcome,
                "category": s.category,
                "tags": s.tags or [],
            }
            for s in similar
        ],
    }
