import sqlite3
from pathlib import Path

DB_FILE = Path("song4u.db")
SCHEMA_FILE = Path("schema.sql")
MIGRATIONS_DIR = Path("migrations")
VIEWS_FILE = Path("views.sql")


def get_connection(path=DB_FILE):
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path=DB_FILE):
    conn = get_connection(path)
    conn.executescript(SCHEMA_FILE.read_text())
    run_migrations(conn)
    conn.executescript(VIEWS_FILE.read_text())
    conn.close()


def run_migrations(conn):
    current_version = conn.execute("PRAGMA user_version").fetchone()[0]

    for migration_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
        version = int(migration_file.name.split("_")[0])
        if version <= current_version:
            continue

        conn.executescript(
            f"BEGIN; {migration_file.read_text()} PRAGMA user_version = {version}; COMMIT;"
        )
        print(f"Applied migration {migration_file.name}")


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


def save_export_play(conn, rows):
    conn.execute(
        """
        INSERT OR IGNORE INTO tracks (track_id, name, album_name, album_artist_name)
        VALUES (:track_id, :name, :album_name, :album_artist_name)
        """,
        rows["track"],
    )
    cursor = conn.execute(
        """
        INSERT OR IGNORE INTO plays
            (played_at, track_id, ms_played, reason_start, reason_end,
             skipped, shuffle, platform, source)
        VALUES
            (:played_at, :track_id, :ms_played, :reason_start, :reason_end,
             :skipped, :shuffle, :platform, :source)
        """,
        rows["play"],
    )
    return cursor.rowcount == 1


if __name__ == "__main__":
    init_db()
    print("Database ready:", DB_FILE)