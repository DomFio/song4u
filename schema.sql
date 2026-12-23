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

DROP VIEW IF EXISTS plays_readable;
CREATE VIEW plays_readable AS
SELECT
    datetime(p.played_at, 'localtime') AS played,
    t.name AS song,
    a.name AS artist,
    t.album_name AS album,
    printf('%d:%02d', t.duration_ms / 60000, (t.duration_ms / 1000) % 60) AS duration,
    p.context_type AS source,
    p.track_id
FROM plays p
JOIN tracks t ON p.track_id = t.track_id
JOIN track_artists ta ON t.track_id = ta.track_id AND ta.position = 0
JOIN artists a ON ta.artist_id = a.artist_id;