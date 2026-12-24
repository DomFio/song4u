DROP VIEW IF EXISTS plays_readable;

CREATE TABLE plays_new (
    played_at     TEXT NOT NULL,
    track_id      TEXT NOT NULL,
    context_type  TEXT,
    context_uri   TEXT,
    ms_played     INTEGER,
    reason_start  TEXT,
    reason_end    TEXT,
    skipped       INTEGER,
    shuffle       INTEGER,
    platform      TEXT,
    source        TEXT NOT NULL DEFAULT 'logger',
    PRIMARY KEY (played_at, track_id),
    FOREIGN KEY (track_id) REFERENCES tracks (track_id)
);

INSERT INTO plays_new (
    played_at, track_id, context_type, context_uri, ms_played,
    reason_start, reason_end, skipped, shuffle, platform, source
)
SELECT
    played_at, track_id, context_type, context_uri, ms_played,
    reason_start, reason_end, skipped, shuffle, platform, source
FROM plays;

DROP TABLE plays;
ALTER TABLE plays_new RENAME TO plays;