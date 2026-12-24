DROP VIEW IF EXISTS plays_readable;
CREATE VIEW plays_readable AS
WITH ordered_plays AS (
    SELECT
        *,
        LEAD(played_at) OVER (ORDER BY played_at) AS next_played_at
    FROM plays
),
plays_with_listen_time AS (
    SELECT
        op.*,
        COALESCE(
            op.ms_played,
            MIN(
                CAST(ROUND((julianday(op.next_played_at) - julianday(op.played_at)) * 86400000) AS INTEGER),
                t.duration_ms
            )
        ) AS listened_ms
    FROM ordered_plays op
    JOIN tracks t ON op.track_id = t.track_id
)
SELECT
    datetime(p.played_at, 'localtime') AS played,
    t.name AS song,
    COALESCE(a.name, t.album_artist_name) AS artist,
    t.album_name AS album,
    CASE
        WHEN t.duration_ms IS NULL THEN NULL
        ELSE printf('%d:%02d', t.duration_ms / 60000, (t.duration_ms / 1000) % 60)
    END AS duration,
    CASE
        WHEN p.listened_ms IS NULL THEN NULL
        ELSE printf('%d:%02d', p.listened_ms / 60000, (p.listened_ms / 1000) % 60)
    END AS listened,
    CASE
        WHEN p.ms_played IS NULL AND p.listened_ms IS NOT NULL THEN 1
        ELSE 0
    END AS listened_is_estimate,
    p.skipped,
    p.reason_start,
    p.reason_end,
    p.shuffle,
    p.context_type AS played_from,
    p.source,
    p.track_id
FROM plays_with_listen_time p
JOIN tracks t ON p.track_id = t.track_id
LEFT JOIN track_artists ta ON t.track_id = ta.track_id AND ta.position = 0
LEFT JOIN artists a ON ta.artist_id = a.artist_id;