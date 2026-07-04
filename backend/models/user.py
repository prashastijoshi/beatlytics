from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from database import Base

class User(Base):
    __tablename__ = "users"

    id           = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    spotify_id   = Column(String, unique=True, nullable=False)
    display_name = Column(String)
    email        = Column(String)
    image_url    = Column(Text)
    country      = Column(String)
    created_at   = Column(DateTime(timezone=True), server_default=func.now())

class SpotifyToken(Base):
    __tablename__ = "spotify_tokens"

    user_id       = Column(UUID(as_uuid=True), primary_key=True)
    access_token  = Column(Text, nullable=False)
    refresh_token = Column(Text, nullable=False)
    expires_at    = Column(DateTime(timezone=True), nullable=False)