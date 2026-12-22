import pytest

import db


@pytest.fixture
def fake_play():
    return {
        "played_at": "2026-12-15T05:12:45.881Z",
        "track": {
            "id": "track1",
            "name": "Test Song",
            "duration_ms": 213000,
            "explicit": True,
            "album": {"name": "Test Album"},
            "artists": [
                {"id": "artist1", "name": "Main Artist"},
                {"id": "artist2", "name": "Featured Artist"},
            ],
        },
        "context": {"type": "playlist", "uri": "spotify:playlist:abc"},
    }


@pytest.fixture
def conn(tmp_path):
    path = tmp_path / "test.db"
    db.init_db(path)
    connection = db.get_connection(path)
    yield connection
    connection.close()