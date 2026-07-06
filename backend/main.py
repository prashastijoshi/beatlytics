from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models.user
import models.artist
import models.track
import models.audio_feature
import models.play_history
import models.top_tracks
import models.top_artists
from routers import auth
from routers import sync
from routers import analytics

app = FastAPI(title="Beatlytics API")

app.add_middleware(
    CORSMiddleware,
    # allow_origins=["http://localhost:5173"],
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173", "https://beatlytics.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"status": "Beatlytics API is running"}

app.include_router(auth.router)
app.include_router(sync.router)
app.include_router(analytics.router)