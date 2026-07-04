from sqlalchemy import Column, String, Float, ForeignKey
from database import Base

class AudioFeature(Base):
    __tablename__ = "audio_features"

    track_id         = Column(String, ForeignKey("tracks.id"), primary_key=True)
    energy           = Column(Float)
    danceability     = Column(Float)
    valence          = Column(Float)
    tempo            = Column(Float)
    acousticness     = Column(Float)
    instrumentalness = Column(Float)
    speechiness      = Column(Float)
    loudness         = Column(Float)