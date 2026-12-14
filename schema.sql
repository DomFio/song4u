CREATE TABLE IF NOT EXISTS tracks (
    track_id    TEXT NOT NULL PRIMARY KEY,
    name        TEXT NOT NULL,
    duration_ms INTEGER,
    explicit    INTEGER,
    album_name  TEXT
);

CREATE TABLE IF NOT EXISTS artists (
    artist_id   TEXT NOT NULL PRIMARY KEY,
    name        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS track_artists (
    track_id    TEXT NOT NULL,
    artist_id   TEXT NOT NULL,
    position    INTEGER NOT NULL,
    PRIMARY KEY (track_id, artist_id),
    FOREIGN KEY (track_id) REFERENCES tracks (track_id),
    FOREIGN KEY (artist_id) REFERENCES artists (artist_id)
);

CREATE TABLE IF NOT EXISTS plays (
    played_at     TEXT NOT NULL PRIMARY KEY,
    track_id      TEXT NOT NULL,
    context_type  TEXT,
    context_uri   TEXT,
    FOREIGN KEY (track_id) REFERENCES tracks (track_id)
);