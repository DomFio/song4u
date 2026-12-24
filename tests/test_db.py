import db
from logger import parse_play


def count_rows(conn, table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_save_play_inserts_new_play(conn, fake_play):
    is_new = db.save_play(conn, parse_play(fake_play))
    assert is_new is True
    assert count_rows(conn, "plays") == 1


def test_save_play_skips_duplicate(conn, fake_play):
    rows = parse_play(fake_play)
    db.save_play(conn, rows)
    is_new = db.save_play(conn, rows)
    assert is_new is False
    assert count_rows(conn, "plays") == 1


def test_replayed_song_is_stored_once(conn, fake_play):
    replay = {**fake_play, "played_at": "2026-12-15T06:00:00.000Z"}
    db.save_play(conn, parse_play(fake_play))
    db.save_play(conn, parse_play(replay))
    assert count_rows(conn, "plays") == 2
    assert count_rows(conn, "tracks") == 1
    assert count_rows(conn, "artists") == 2
    assert count_rows(conn, "track_artists") == 2


def test_plays_readable_view(conn, fake_play):
    db.save_play(conn, parse_play(fake_play))
    row = conn.execute("SELECT song, artist, album, duration FROM plays_readable").fetchone()
    assert row == ("Test Song", "Main Artist", "Test Album", "3:33")


def test_plays_readable_falls_back_to_album_artist(conn):
    conn.execute(
        "INSERT INTO tracks (track_id, name, album_name, album_artist_name) "
        "VALUES ('t2', 'Imported Song', 'Old Album', 'Old Artist')"
    )
    conn.execute(
        "INSERT INTO plays (played_at, track_id, ms_played, source) "
        "VALUES ('2019-05-02T10:00:00.000Z', 't2', 95608, 'export')"
    )
    row = conn.execute(
        "SELECT song, artist, duration, listened, source FROM plays_readable"
    ).fetchone()
    assert row == ("Imported Song", "Old Artist", None, "1:35", "export")


def test_listened_is_estimated_from_gap_and_capped(conn, fake_play):
    # Song is 3:33 long. The next play starts 30s later, the one after that 10 min later.
    first = fake_play
    second = {**fake_play, "played_at": "2026-12-15T05:13:15.881Z"}
    third = {**fake_play, "played_at": "2026-12-15T05:23:15.881Z"}
    for play in (first, second, third):
        db.save_play(conn, parse_play(play))

    rows = conn.execute(
        "SELECT listened, listened_is_estimate FROM plays_readable ORDER BY played"
    ).fetchall()
    assert rows == [("0:30", 1), ("3:33", 1), (None, 0)]


def test_different_songs_at_same_time_are_both_kept(conn, fake_play):
    other_song = {**fake_play, "track": {**fake_play["track"], "id": "track2"}}
    db.save_play(conn, parse_play(fake_play))
    is_new = db.save_play(conn, parse_play(other_song))
    assert is_new is True
    assert count_rows(conn, "plays") == 2