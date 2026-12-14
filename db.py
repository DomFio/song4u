import sqlite3
from pathlib import Path

DB_FILE = Path("song4u.db")
SCHEMA_FILE = Path("schema.sql")


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA_FILE.read_text())
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database ready:", DB_FILE)