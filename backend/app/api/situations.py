from datetime import date
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.situation import Situation
from app.services.ingestion import save_situation, extract_fields_from_text
from app.services.parser import parse_file

router = APIRouter(prefix="/situations", tags=["situations"])


class SituationCreate(BaseModel):
    date: date
    title: str | None = None
    situation: str
    context: str | None = None
    decision: str | None = None
    outcome: str | None = None
    category: str | None = None
    tags: list[str] = []
    importance: float = 0.5
    confidence: float = 0.8
    status: str = "active"
    memory_type: str = "episode"


class SituationResponse(BaseModel):
    id: str
    date: date
    title: str | None
    situation: str
    context: str | None
    decision: str | None
    outcome: str | None
    category: str | None
    tags: list[str]
    importance: float
    confidence: float
    status: str
    memory_type: str

    model_config = {"from_attributes": True}


@router.post("/", response_model=SituationResponse, status_code=201)
def create_situation(payload: SituationCreate, db: Session = Depends(get_db)):
    saved = save_situation(db, payload.model_dump())
    return _to_response(saved)


@router.post("/upload", response_model=SituationResponse, status_code=201)
async def upload_situation(file: UploadFile = File(...), db: Session = Depends(get_db)):
    allowed = {"pdf", "csv", "txt"}
    ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename else ""
    if ext not in allowed:
        raise HTTPException(400, f"Unsupported file type: {ext}. Use pdf, csv or txt.")

    content = await file.read()
    raw_text = parse_file(file.filename, content)
    structured = extract_fields_from_text(raw_text)
    saved = save_situation(db, structured)
    return _to_response(saved)


@router.get("/", response_model=list[SituationResponse])
def list_situations(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    items = db.query(Situation).order_by(Situation.date.desc()).offset(skip).limit(limit).all()
    return [_to_response(s) for s in items]


@router.delete("/{situation_id}", status_code=204)
def delete_situation(situation_id: str, db: Session = Depends(get_db)):
    s = db.query(Situation).filter(Situation.id == situation_id).first()
    if not s:
        raise HTTPException(404, "Situation not found")
    db.delete(s)
    db.commit()


def _to_response(s: Situation) -> dict:
    return {
        "id": str(s.id),
        "date": s.date,
        "title": s.title,
        "situation": s.situation,
        "context": s.context,
        "decision": s.decision,
        "outcome": s.outcome,
        "category": s.category,
        "tags": s.tags or [],
        "importance": s.importance,
        "confidence": s.confidence,
        "status": s.status,
        "memory_type": s.memory_type,
    }
