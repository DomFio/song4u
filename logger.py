from datetime import datetime

import db
import spotify


def fetch_recent_plays():
    data = spotify.spotify_get("/me/player/recently-played", {"limit": 50})
    return data["items"]


def parse_play(item):
    track = item["track"]
    context = item.get("context") or {}

    track_row = {
        "track_id": track["id"],
        "name": track["name"],
        "duration_ms": track["duration_ms"],
        "explicit": int(track["explicit"]),
        "album_name": track["album"]["name"],
    }

    artist_rows = [
        {"artist_id": artist["id"], "name": artist["name"]}
        for artist in track["artists"]
    ]

    track_artist_rows = [
        {"track_id": track["id"], "artist_id": artist["id"], "position": position}
        for position, artist in enumerate(track["artists"])
    ]

    play_row = {
        "played_at": item["played_at"],
        "track_id": track["id"],
        "context_type": context.get("type"),
        "context_uri": context.get("uri"),
    }

    return {
        "track": track_row,
        "artists": artist_rows,
        "track_artists": track_artist_rows,
        "play": play_row,
    }


def run():
    plays = fetch_recent_plays()
    conn = db.get_connection()
    new_count = 0

    with conn:
        for item in plays:
            if not item["track"].get("id"):
                continue
            if db.save_play(conn, parse_play(item)):
                new_count += 1

    conn.close()
    return len(plays), new_count


if __name__ == "__main__":
    db.init_db()
    fetched, new = run()
    print(f"{datetime.now():%Y-%m-%d %H:%M} | fetched {fetched}, saved {new} new")