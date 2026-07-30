from openai import OpenAI
from app.core.config import settings

_client = OpenAI(api_key=settings.openai_api_key)
EMBEDDING_MODEL = "text-embedding-3-small"


def embed_text(text: str) -> list[float]:
    response = _client.embeddings.create(input=text, model=EMBEDDING_MODEL)
    return response.data[0].embedding


def build_situation_text(data: dict) -> str:
    """Concatenate situation fields into a single string for embedding."""
    parts = [
        data.get("title", ""),
        data.get("situation", ""),
        data.get("context", ""),
        data.get("decision", ""),
        data.get("outcome", ""),
        " ".join(data.get("tags") or []),
    ]
    return " ".join(p for p in parts if p)
