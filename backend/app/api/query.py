from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.query import answer_query

router = APIRouter(prefix="/query", tags=["query"])


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5


class SituationSnippet(BaseModel):
    id: str
    date: str
    title: str | None
    situation: str
    decision: str | None
    outcome: str | None
    category: str | None
    tags: list[str]


class QueryResponse(BaseModel):
    answer: str
    situations: list[SituationSnippet]


@router.post("/", response_model=QueryResponse)
def query_assistant(payload: QueryRequest, db: Session = Depends(get_db)):
    result = answer_query(db, payload.question, payload.top_k)
    return result
