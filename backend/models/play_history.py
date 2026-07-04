from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import uuid

class PlayHistory(Base):
    __tablename__ = "play_history"

    id        = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id   = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    track_id  = Column(String, ForeignKey("tracks.id"))
    played_at = Column(DateTime(timezone=True), nullable=False)
    context   = Column(String)

    __table_args__ = (
        UniqueConstraint("user_id", "track_id", "played_at", name="uq_play_history"),
    )