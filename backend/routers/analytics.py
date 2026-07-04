from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services import analytics_engine

router = APIRouter(prefix="/analytics", tags=["analytics"])

def get_user(spotify_id: str, db: Session):
    return db.query(User).filter(User.spotify_id == spotify_id).first()

@router.get("/top-tracks/{spotify_id}")
def top_tracks(spotify_id: str, time_range: str = "medium_term", limit: int = 10, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return analytics_engine.get_top_tracks(user.id, db, time_range, limit)

@router.get("/top-artists/{spotify_id}")
def top_artists(spotify_id: str, time_range: str = "medium_term", limit: int = 10, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return analytics_engine.get_top_artists(user.id, db, time_range, limit)

@router.get("/top-genres/{spotify_id}")
def top_genres(spotify_id: str, time_range: str = "medium_term", limit: int = 10, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return analytics_engine.get_top_genres(user.id, db, time_range, limit)

@router.get("/listening-activity/{spotify_id}")
def listening_activity(spotify_id: str, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return {
        "by_hour": analytics_engine.get_listening_activity(user.id, db),
        "by_day": analytics_engine.get_listening_by_day(user.id, db),
    }

@router.get("/recently-played/{spotify_id}")
def recently_played(spotify_id: str, limit: int = 20, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return analytics_engine.get_recently_played(user.id, db, limit)

@router.get("/decade-breakdown/{spotify_id}")
def decade_breakdown(spotify_id: str, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return analytics_engine.get_decade_breakdown(user.id, db)

@router.get("/audio-profile/{spotify_id}")
def audio_profile(spotify_id: str, db: Session = Depends(get_db)):
    user = get_user(spotify_id, db)
    if not user:
        return {"error": "User not found"}
    return analytics_engine.get_audio_profile(user.id, db)