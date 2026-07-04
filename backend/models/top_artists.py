from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from database import Base

class UserTopArtist(Base):
    __tablename__ = "user_top_artists"

    user_id    = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    artist_id  = Column(String, ForeignKey("artists.id"), primary_key=True)
    time_range = Column(String, primary_key=True)
    rank       = Column(Integer)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())