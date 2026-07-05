from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from database import get_db
from models.user import User, SpotifyToken
from config import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI, JWT_SECRET_KEY
from jose import jwt
import os

router = APIRouter(prefix="/auth", tags=["auth"])

def get_spotify_oauth():
    return SpotifyOAuth(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET,
        redirect_uri=SPOTIFY_REDIRECT_URI,
        scope="user-read-recently-played user-top-read user-read-email playlist-read-private"
    )

@router.get("/login")
def login():
    sp_oauth = get_spotify_oauth()
    auth_url = sp_oauth.get_authorize_url()
    return RedirectResponse(auth_url)

@router.get("/callback")
def callback(code: str, db: Session = Depends(get_db)):
    sp_oauth = get_spotify_oauth()

    # Exchange code for tokens
    token_info = sp_oauth.get_access_token(code)

    # Get user profile from Spotify
    sp = spotipy.Spotify(auth=token_info["access_token"])
    spotify_user = sp.current_user()

    # Upsert user in database
    user = db.query(User).filter(User.spotify_id == spotify_user["id"]).first()
    if not user:
        user = User(
            spotify_id=spotify_user["id"],
            display_name=spotify_user.get("display_name"),
            email=spotify_user.get("email"),
            image_url=spotify_user["images"][0]["url"] if spotify_user.get("images") else None,
            country=spotify_user.get("country"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    # Save or update tokens
    existing_token = db.query(SpotifyToken).filter(SpotifyToken.user_id == user.id).first()
    expires_at = datetime.utcnow() + timedelta(seconds=token_info["expires_in"])

    if existing_token:
        existing_token.access_token = token_info["access_token"]
        existing_token.refresh_token = token_info["refresh_token"]
        existing_token.expires_at = expires_at
    else:
        new_token = SpotifyToken(
            user_id=user.id,
            access_token=token_info["access_token"],
            refresh_token=token_info["refresh_token"],
            expires_at=expires_at,
        )
        db.add(new_token)

    db.commit()

    # Create a JWT for the frontend to use
    jwt_token = jwt.encode(
        {"user_id": str(user.id), "exp": datetime.utcnow() + timedelta(days=7)},
        JWT_SECRET_KEY,
        algorithm="HS256"
    )

    # Redirect to frontend with token
    # return RedirectResponse(f"http://127.0.0.1:5173?token={jwt_token}&spotify_id={user.spotify_id}")
    frontend_url = os.getenv("FRONTEND_URL", "http://127.0.0.1:5173")
    return RedirectResponse(f"{frontend_url}?token={jwt_token}&spotify_id={user.spotify_id}")