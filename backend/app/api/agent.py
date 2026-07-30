from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.agent.graph import build_agent

router = APIRouter(prefix="/agent", tags=["agent"])


class AgentRequest(BaseModel):
    text: str


class AgentResponse(BaseModel):
    answer: str
    intent: str
    retrieved: list[dict]
    saved: bool


@router.post("/process", response_model=AgentResponse)
def process(payload: AgentRequest, db: Session = Depends(get_db)):
    agent = build_agent(db)
    result = agent.invoke({"user_input": payload.text})
    return AgentResponse(
        answer=result.get("final_answer", ""),
        intent=result.get("intent", ""),
        retrieved=result.get("retrieved", []),
        saved=result.get("write_decision") == "SAVE",
    )
