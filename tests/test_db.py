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