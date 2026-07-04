from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from database import Base

class UserTopTrack(Base):
    __tablename__ = "user_top_tracks"

    user_id    = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    track_id   = Column(String, ForeignKey("tracks.id"), primary_key=True)
    time_range = Column(String, primary_key=True)
    rank       = Column(Integer)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())