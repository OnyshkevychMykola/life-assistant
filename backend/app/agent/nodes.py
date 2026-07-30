"""LangGraph node functions for the contextual memory agent."""
import json
from datetime import date
from openai import OpenAI
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.config import settings
from app.services.embedding import embed_text
from app.services.ingestion import save_situation
from app.agent.state import AgentState

_client = OpenAI(api_key=settings.openai_api_key)

_CLASSIFY_PROMPT = """You are an intent classifier for a personal memory assistant.

Classify the user input into one of two intents:
- "save_situation": the user is describing a past event, situation, experience, or outcome they want to remember
- "ask_for_advice": the user is asking for advice, guidance, or looking for similar past experiences

Respond with ONLY a JSON object:
{{"intent": "save_situation"}} or {{"intent": "ask_for_advice"}}

User input:
{user_input}"""

_WRITE_DECISION_PROMPT = """You are a memory management agent. Decide whether the following interaction should be saved as a long-term personal memory episode.

Save (SAVE) ONLY if one of these is true:
- The user EXPLICITLY asked to save/remember something (e.g., "запиши", "запам'ятай", "хочу зберегти", "save this")
- The user described a PERSONAL EXPERIENCE they lived through, with a clear outcome or lesson learned

Skip (SKIP) if any of these apply:
- It is a general question (recipes, facts, definitions, prices, how-to instructions)
- It is a request for advice or information without a personal experience described
- It is a simple factual lookup or search
- There is no specific personal situation or outcome in the user's message
- The topic is general knowledge, not personal history

When in doubt — SKIP. Only save clear personal experiences or explicit save requests.

If SAVE, also extract structured fields for storage.

Respond ONLY with valid JSON:
{{
  "decision": "SAVE" or "SKIP",
  "title": "short title (max 10 words) or null",
  "situation": "description or null",
  "context": "background or null",
  "decision_taken": "what was decided or null",
  "outcome": "result or null",
  "category": "finances|vacation|household|communication|family|health|work|other or null",
  "tags": ["tag1", "tag2"],
  "importance": 0.0-1.0,
  "confidence": 0.0-1.0,
  "memory_type": "episode|fact|preference|constraint|procedure|decision"
}}

User input: {user_input}
Agent synthesis: {synthesis}"""

_SYNTHESIS_PROMPT = """You are a wise personal assistant helping based on past experience.

Current question or situation:
{user_input}

Similar past situations from memory:
{situations_block}

Based on this past experience:
1. Briefly summarize the relevant situations and their outcomes (include dates)
2. Give a concrete recommendation for the current situation

Respond in Ukrainian. Be specific and practical."""

_NO_MEMORY_PROMPT = """You are a wise personal assistant.

The user asked: {user_input}

There are no similar past situations in memory yet. Provide a helpful general answer and suggest the user add more experiences to build a useful knowledge base.

Respond in Ukrainian."""


def classify_intent_node(state: AgentState) -> dict:
    prompt = _CLASSIFY_PROMPT.format(user_input=state["user_input"])
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    try:
        data = json.loads(response.choices[0].message.content.strip())
        intent = data.get("intent", "ask_for_advice")
    except (json.JSONDecodeError, KeyError):
        intent = "ask_for_advice"
    return {"intent": intent}


def retrieve_node(state: AgentState, db: Session) -> dict:
    query_embedding = embed_text(state["user_input"])
    embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"

    rows = db.execute(
        text(
            """
            SELECT id, date, title, situation, context, decision, outcome,
                   category, tags, importance, confidence, status, memory_type,
                   1 - (embedding <=> CAST(:embedding AS vector)) AS similarity
            FROM situations
            WHERE status = 'active'
            ORDER BY embedding <=> CAST(:embedding AS vector)
            LIMIT 5
            """
        ),
        {"embedding": embedding_str},
    ).fetchall()

    retrieved = [
        {
            "id": str(row.id),
            "date": row.date.strftime("%d.%m.%Y") if row.date else "",
            "title": row.title,
            "situation": row.situation,
            "context": row.context,
            "decision": row.decision,
            "outcome": row.outcome,
            "category": row.category,
            "tags": row.tags or [],
            "importance": row.importance,
            "confidence": row.confidence,
            "similarity": round(float(row.similarity), 3),
        }
        for row in rows
    ]
    return {"retrieved": retrieved}


def _format_situations_block(situations: list[dict]) -> str:
    blocks = []
    for i, s in enumerate(situations, 1):
        parts = [f"[{i}] Дата: {s['date']}"]
        if s.get("title"):
            parts.append(f"Назва: {s['title']}")
        parts.append(f"Ситуація: {s['situation']}")
        if s.get("context"):
            parts.append(f"Контекст: {s['context']}")
        if s.get("decision"):
            parts.append(f"Рішення: {s['decision']}")
        if s.get("outcome"):
            parts.append(f"Результат: {s['outcome']}")
        blocks.append("\n".join(parts))
    return "\n\n---\n\n".join(blocks)


def synthesize_node(state: AgentState) -> dict:
    retrieved = state.get("retrieved", [])

    if not retrieved:
        prompt = _NO_MEMORY_PROMPT.format(user_input=state["user_input"])
    else:
        situations_block = _format_situations_block(retrieved)
        prompt = _SYNTHESIS_PROMPT.format(
            user_input=state["user_input"],
            situations_block=situations_block,
        )

    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )
    synthesis = response.choices[0].message.content.strip()
    return {"synthesis": synthesis, "final_answer": synthesis}


def write_decision_node(state: AgentState) -> dict:
    prompt = _WRITE_DECISION_PROMPT.format(
        user_input=state["user_input"],
        synthesis=state.get("synthesis", ""),
    )
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    try:
        data = json.loads(response.choices[0].message.content.strip())
    except json.JSONDecodeError:
        return {"write_decision": "SKIP", "new_episode": None}

    decision = data.get("decision", "SKIP")
    if decision != "SAVE":
        return {"write_decision": "SKIP", "new_episode": None}

    episode = {
        "title": data.get("title"),
        "situation": data.get("situation") or state["user_input"],
        "context": data.get("context"),
        "decision": data.get("decision_taken"),
        "outcome": data.get("outcome"),
        "category": data.get("category"),
        "tags": data.get("tags") or [],
        "importance": float(data.get("importance", 0.7)),
        "confidence": float(data.get("confidence", 0.8)),
        "memory_type": data.get("memory_type", "episode"),
        "status": "active",
        "date": date.today().isoformat(),
    }
    return {"write_decision": "SAVE", "new_episode": episode}


def save_episode_node(state: AgentState, db: Session) -> dict:
    episode = state.get("new_episode")
    if not episode:
        return {}
    situation = save_situation(db, episode)
    situation.importance = episode.get("importance", 0.7)
    situation.confidence = episode.get("confidence", 0.8)
    situation.memory_type = episode.get("memory_type", "episode")
    situation.status = episode.get("status", "active")
    db.commit()
    return {}
