from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.spotify_client import sync_user_data
from models.user import User

router = APIRouter(prefix="/sync", tags=["sync"])

@router.post("/trigger/{spotify_id}")
def trigger_sync(spotify_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.spotify_id == spotify_id).first()
    if not user:
        return {"error": "User not found"}
    print(f"Starting sync for user: {user.id}")
    try:
        sync_user_data(user.id, db)
        return {"status": "Sync complete"}
    except Exception as e:
        print(f"Sync error: {e}")
        return {"error": str(e)}

@router.get("/test-recent/{spotify_id}")
def test_recent(spotify_id: str, db: Session = Depends(get_db)):
    from services.spotify_client import get_spotify_client
    from models.user import User
    user = db.query(User).filter(User.spotify_id == spotify_id).first()
    sp = get_spotify_client(user.id, db)
    try:
        results = sp.current_user_recently_played(limit=5)
        items = results["items"]
        return {
            "count": len(items),
            "first_track": items[0]["track"]["name"] if items else "none",
            "played_at": items[0]["played_at"] if items else "none"
        }
    except Exception as e:
        return {"error": str(e)}