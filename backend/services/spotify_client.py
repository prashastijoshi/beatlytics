import spotipy
from spotipy.oauth2 import SpotifyOAuth
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from config import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI
from models.track import Track
from models.artist import Artist
from models.audio_feature import AudioFeature
from models.play_history import PlayHistory
from models.top_tracks import UserTopTrack
from models.top_artists import UserTopArtist
from models.user import SpotifyToken
import uuid
from datetime import datetime, timezone, timedelta
from config import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI
from spotipy.oauth2 import SpotifyOAuth

def get_spotify_client(user_id: uuid.UUID, db: Session):
    token = db.query(SpotifyToken).filter(SpotifyToken.user_id == user_id).first()
    if not token:
        raise Exception("No token found for user")

    # Check if token is expired and refresh it
    now = datetime.now(timezone.utc)
    if token.expires_at.tzinfo is None:
        from datetime import timezone as tz
        expires_at = token.expires_at.replace(tzinfo=timezone.utc)
    else:
        expires_at = token.expires_at

    if now >= expires_at:
        sp_oauth = SpotifyOAuth(
            client_id=SPOTIFY_CLIENT_ID,
            client_secret=SPOTIFY_CLIENT_SECRET,
            redirect_uri=SPOTIFY_REDIRECT_URI,
        )
        new_token = sp_oauth.refresh_access_token(token.refresh_token)
        token.access_token = new_token["access_token"]
        token.expires_at = datetime.now(timezone.utc) + timedelta(seconds=new_token["expires_in"])
        db.commit()

    return spotipy.Spotify(auth=token.access_token)

def sync_user_data(user_id: uuid.UUID, db: Session):
    sp = get_spotify_client(user_id, db)

    # Sync top artists
    for time_range in ["short_term", "medium_term", "long_term"]:
        results = sp.current_user_top_artists(limit=50, time_range=time_range)
        for rank, item in enumerate(results["items"], start=1):
            # Upsert artist
            artist = db.query(Artist).filter(Artist.id == item["id"]).first()
            if not artist:
                artist = Artist(
                    id=item["id"],
                    name=item["name"],
                    genres=item.get("genres", []),
                    popularity=item.get("popularity"),
                    image_url=item["images"][0]["url"] if item.get("images") else None,
                )
                db.add(artist)

            # Upsert top artist entry
            existing = db.query(UserTopArtist).filter_by(
                user_id=user_id, artist_id=item["id"], time_range=time_range
            ).first()
            if existing:
                existing.rank = rank
                existing.fetched_at = datetime.now(timezone.utc)
            else:
                db.add(UserTopArtist(
                    user_id=user_id,
                    artist_id=item["id"],
                    time_range=time_range,
                    rank=rank,
                ))
        db.commit()

    # Sync top tracks
    for time_range in ["short_term", "medium_term", "long_term"]:
        results = sp.current_user_top_tracks(limit=50, time_range=time_range)
        track_ids = []
        for rank, item in enumerate(results["items"], start=1):
            # Upsert track FIRST and commit immediately
            track = db.query(Track).filter(Track.id == item["id"]).first()
            if not track:
                release_year = None
                rd = item.get("album", {}).get("release_date", "")
                if rd:
                    release_year = int(rd[:4])
                track = Track(
                    id=item["id"],
                    name=item["name"],
                    artist_ids=[a["id"] for a in item.get("artists", [])],
                    album_name=item.get("album", {}).get("name"),
                    album_art=item["album"]["images"][0]["url"] if item.get("album", {}).get("images") else None,
                    duration_ms=item.get("duration_ms"),
                    release_year=release_year,
                    popularity=item.get("popularity"),
                )
                db.add(track)
                db.commit()  # commit track before referencing it
                track_ids.append(item["id"])

            # Now safe to upsert top track entry
            existing = db.query(UserTopTrack).filter_by(
                user_id=user_id, track_id=item["id"], time_range=time_range
            ).first()
            if existing:
                existing.rank = rank
                existing.fetched_at = datetime.now(timezone.utc)
            else:
                db.add(UserTopTrack(
                    user_id=user_id,
                    track_id=item["id"],
                    time_range=time_range,
                    rank=rank,
                ))
            db.commit()

        # Fetch audio features in batches of 100
        try:
            for i in range(0, len(track_ids), 100):
                batch = track_ids[i:i+100]
                features = sp.audio_features(batch)
                for f in features:
                    if not f:
                        continue
                    existing_af = db.query(AudioFeature).filter(AudioFeature.track_id == f["id"]).first()
                    if not existing_af:
                        db.add(AudioFeature(
                            track_id=f["id"],
                            energy=f.get("energy"),
                            danceability=f.get("danceability"),
                            valence=f.get("valence"),
                            tempo=f.get("tempo"),
                            acousticness=f.get("acousticness"),
                            instrumentalness=f.get("instrumentalness"),
                            speechiness=f.get("speechiness"),
                            loudness=f.get("loudness"),
                        ))
                db.commit()
        except Exception as e:
            print(f"Audio features skipped: {e}")

    # Sync recently played
    results = sp.current_user_recently_played(limit=50)
    for item in results["items"]:
        track = item["track"]
        played_at = datetime.fromisoformat(item["played_at"].replace("Z", "+00:00"))

        # Upsert track FIRST
        existing_track = db.query(Track).filter(Track.id == track["id"]).first()
        if not existing_track:
            release_year = None
            rd = track.get("album", {}).get("release_date", "")
            if rd:
                try:
                    release_year = int(rd[:4])
                except:
                    pass
            db.add(Track(
                id=track["id"],
                name=track["name"],
                artist_ids=[a["id"] for a in track.get("artists", [])],
                album_name=track.get("album", {}).get("name"),
                album_art=track["album"]["images"][0]["url"] if track.get("album", {}).get("images") else None,
                duration_ms=track.get("duration_ms"),
                release_year=release_year,
                popularity=track.get("popularity"),
            ))
            db.commit()  # commit track before inserting play history

        # Now insert play history
        existing_play = db.query(PlayHistory).filter_by(
            user_id=user_id,
            track_id=track["id"],
            played_at=played_at
        ).first()
        if not existing_play:
            db.add(PlayHistory(
                user_id=user_id,
                track_id=track["id"],
                played_at=played_at,
            ))
            db.commit()


    print(f"Sync complete for user {user_id}")