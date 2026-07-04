from sqlalchemy.orm import Session
from sqlalchemy import text
import uuid

def get_top_tracks(user_id: uuid.UUID, db: Session, time_range: str = "medium_term", limit: int = 10):
    result = db.execute(text("""
        SELECT t.id, t.name, t.artist_ids, t.album_art, t.popularity, utt.rank
        FROM user_top_tracks utt
        JOIN tracks t ON t.id = utt.track_id
        WHERE utt.user_id = :user_id AND utt.time_range = :time_range
        ORDER BY utt.rank ASC
        LIMIT :limit
    """), {"user_id": user_id, "time_range": time_range, "limit": limit})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_top_artists(user_id: uuid.UUID, db: Session, time_range: str = "medium_term", limit: int = 10):
    result = db.execute(text("""
        SELECT a.id, a.name, a.genres, a.image_url, a.popularity, uta.rank
        FROM user_top_artists uta
        JOIN artists a ON a.id = uta.artist_id
        WHERE uta.user_id = :user_id AND uta.time_range = :time_range
        ORDER BY uta.rank ASC
        LIMIT :limit
    """), {"user_id": user_id, "time_range": time_range, "limit": limit})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_top_genres(user_id: uuid.UUID, db: Session, time_range: str = "medium_term", limit: int = 10):
    result = db.execute(text("""
        SELECT genre, COUNT(*) as count
        FROM user_top_artists uta
        JOIN artists a ON a.id = uta.artist_id
        JOIN LATERAL UNNEST(a.genres) AS genre ON true
        WHERE uta.user_id = :user_id AND uta.time_range = :time_range
        GROUP BY genre
        ORDER BY count DESC
        LIMIT :limit
    """), {"user_id": user_id, "time_range": time_range, "limit": limit})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_listening_activity(user_id: uuid.UUID, db: Session):
    result = db.execute(text("""
        SELECT
            EXTRACT(hour FROM played_at AT TIME ZONE 'Asia/Kolkata') AS hour,
            COUNT(*) as plays
        FROM play_history
        WHERE user_id = :user_id
        GROUP BY hour
        ORDER BY hour ASC
    """), {"user_id": user_id})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_listening_by_day(user_id: uuid.UUID, db: Session):
    result = db.execute(text("""
        SELECT
            TO_CHAR(played_at AT TIME ZONE 'Asia/Kolkata', 'Day') AS day,
            EXTRACT(dow FROM played_at AT TIME ZONE 'Asia/Kolkata') AS day_num,
            COUNT(*) as plays
        FROM play_history
        WHERE user_id = :user_id
        GROUP BY day, day_num
        ORDER BY day_num ASC
    """), {"user_id": user_id})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_recently_played(user_id: uuid.UUID, db: Session, limit: int = 20):
    result = db.execute(text("""
        SELECT t.id, t.name, t.artist_ids, t.album_art, ph.played_at
        FROM play_history ph
        JOIN tracks t ON t.id = ph.track_id
        WHERE ph.user_id = :user_id
        ORDER BY ph.played_at DESC
        LIMIT :limit
    """), {"user_id": user_id, "limit": limit})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_decade_breakdown(user_id: uuid.UUID, db: Session):
    result = db.execute(text("""
        SELECT
            (FLOOR(t.release_year / 10) * 10)::int AS decade,
            COUNT(*) as count
        FROM user_top_tracks utt
        JOIN tracks t ON t.id = utt.track_id
        WHERE utt.user_id = :user_id
        AND t.release_year IS NOT NULL
        GROUP BY decade
        ORDER BY decade ASC
    """), {"user_id": user_id})
    rows = result.mappings().all()
    return [dict(row) for row in rows]

def get_audio_profile(user_id: uuid.UUID, db: Session):
    result = db.execute(text("""
        SELECT
            ROUND(AVG(af.energy)::numeric, 2) as avg_energy,
            ROUND(AVG(af.danceability)::numeric, 2) as avg_danceability,
            ROUND(AVG(af.valence)::numeric, 2) as avg_valence,
            ROUND(AVG(af.tempo)::numeric, 2) as avg_tempo,
            ROUND(AVG(af.acousticness)::numeric, 2) as avg_acousticness
        FROM user_top_tracks utt
        JOIN audio_features af ON af.track_id = utt.track_id
        WHERE utt.user_id = :user_id
    """), {"user_id": user_id})
    rows = result.mappings().all()
    return dict(rows[0]) if rows else {}