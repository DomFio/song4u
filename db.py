import sqlite3
from pathlib import Path

DB_FILE = Path("song4u.db")
SCHEMA_FILE = Path("schema.sql")


def get_connection(path=DB_FILE):
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path=DB_FILE):
    conn = get_connection(path)
    conn.executescript(SCHEMA_FILE.read_text())
    conn.close()


def save_play(conn, rows):
    conn.execute(
        """
        INSERT OR IGNORE INTO tracks (track_id, name, duration_ms, explicit, album_name)
        VALUES (:track_id, :name, :duration_ms, :explicit, :album_name)
        """,
        rows["track"],
    )
    conn.executemany(
        "INSERT OR IGNORE INTO artists (artist_id, name) VALUES (:artist_id, :name)",
        rows["artists"],
    )
    conn.executemany(
        """
        INSERT OR IGNORE INTO track_artists (track_id, artist_id, position)
        VALUES (:track_id, :artist_id, :position)
        """,
        rows["track_artists"],
    )
    cursor = conn.execute(
        """
        INSERT OR IGNORE INTO plays (played_at, track_id, context_type, context_uri)
        VALUES (:played_at, :track_id, :context_type, :context_uri)
        """,
        rows["play"],
    )
    return cursor.rowcount == 1


if __name__ == "__main__":
    init_db()
    print("Database ready:", DB_FILE)