"""Extract structured fields from raw text using LLM, then save to DB."""
import json
import uuid
from datetime import date
from openai import OpenAI
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.situation import Situation
from app.services.embedding import embed_text, build_situation_text

_client = OpenAI(api_key=settings.openai_api_key)

EXTRACT_PROMPT = """You are a data extraction assistant. Given raw text that describes a life situation or dilemma, extract the following fields and return ONLY valid JSON (no markdown, no explanation):

{
  "date": "YYYY-MM-DD or null if unknown",
  "title": "short title (max 10 words)",
  "situation": "description of the situation/dilemma",
  "context": "background context or null",
  "decision": "what was decided or null",
  "outcome": "how it ended or null",
  "category": "one of: finances, vacation, household, communication, family, health, work, other",
  "tags": ["tag1", "tag2"]
}

Raw text:
"""


def extract_fields_from_text(raw_text: str) -> dict:
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": EXTRACT_PROMPT + raw_text}],
        temperature=0,
    )
    content = response.choices[0].message.content.strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"situation": raw_text, "date": None}


def save_situation(db: Session, data: dict) -> Situation:
    text_for_embedding = build_situation_text(data)
    embedding = embed_text(text_for_embedding)

    raw_date = data.get("date")
    if isinstance(raw_date, str):
        try:
            situation_date = date.fromisoformat(raw_date)
        except ValueError:
            situation_date = date.today()
    elif isinstance(raw_date, date):
        situation_date = raw_date
    else:
        situation_date = date.today()

    situation = Situation(
        id=uuid.uuid4(),
        date=situation_date,
        title=data.get("title"),
        situation=data.get("situation", ""),
        context=data.get("context"),
        decision=data.get("decision"),
        outcome=data.get("outcome"),
        category=data.get("category"),
        tags=data.get("tags") or [],
        embedding=embedding,
    )
    db.add(situation)
    db.commit()
    db.refresh(situation)
    return situation
