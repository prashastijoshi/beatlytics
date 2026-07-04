from sqlalchemy import Column, String, Integer, Text, ARRAY
from database import Base

class Track(Base):
    __tablename__ = "tracks"

    id           = Column(String, primary_key=True)
    name         = Column(String, nullable=False)
    artist_ids   = Column(ARRAY(String))
    album_name   = Column(String)
    album_art    = Column(Text)
    duration_ms  = Column(Integer)
    release_year = Column(Integer)
    popularity   = Column(Integer)