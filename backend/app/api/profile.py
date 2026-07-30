from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.profile import ProfileContext

router = APIRouter(prefix="/profile", tags=["profile"])

PROFILE_KEY = "main"


class ProfilePayload(BaseModel):
    content: str


class ProfileResponse(BaseModel):
    content: str
    updated_at: str | None = None


@router.get("/", response_model=ProfileResponse)
def get_profile(db: Session = Depends(get_db)):
    record = db.query(ProfileContext).filter_by(key=PROFILE_KEY).first()
    if not record:
        return ProfileResponse(content="")
    return ProfileResponse(
        content=record.content,
        updated_at=record.updated_at.isoformat() if record.updated_at else None,
    )


@router.put("/", response_model=ProfileResponse)
def save_profile(payload: ProfilePayload, db: Session = Depends(get_db)):
    record = db.query(ProfileContext).filter_by(key=PROFILE_KEY).first()
    if record:
        record.content = payload.content
    else:
        record = ProfileContext(key=PROFILE_KEY, content=payload.content)
        db.add(record)
    db.commit()
    db.refresh(record)
    return ProfileResponse(
        content=record.content,
        updated_at=record.updated_at.isoformat() if record.updated_at else None,
    )
