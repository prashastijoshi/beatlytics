from sqlalchemy import Column, String, Integer, Text, ARRAY
from database import Base

class Artist(Base):
    __tablename__ = "artists"

    id         = Column(String, primary_key=True)
    name       = Column(String, nullable=False)
    genres     = Column(ARRAY(String))
    popularity = Column(Integer)
    image_url  = Column(Text)