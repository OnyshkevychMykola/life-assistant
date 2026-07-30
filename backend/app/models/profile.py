from sqlalchemy import Column, String, Text, DateTime, func
from app.core.database import Base


class ProfileContext(Base):
    __tablename__ = "profile_context"

    key = Column(String(100), primary_key=True)
    content = Column(Text, nullable=False, default="")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
