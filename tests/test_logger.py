from logger import parse_play


def test_parse_play_track_row(fake_play):
    rows = parse_play(fake_play)
    assert rows["track"] == {
        "track_id": "track1",
        "name": "Test Song",
        "duration_ms": 213000,
        "explicit": 1,
        "album_name": "Test Album",
    }


def test_parse_play_artist_positions(fake_play):
    rows = parse_play(fake_play)
    positions = [(row["artist_id"], row["position"]) for row in rows["track_artists"]]
    assert positions == [("artist1", 0), ("artist2", 1)]


def test_parse_play_without_context(fake_play):
    play = {**fake_play, "context": None}
    rows = parse_play(play)
    assert rows["play"]["context_type"] is None
    assert rows["play"]["context_uri"] is None