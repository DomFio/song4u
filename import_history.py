import json
from datetime import datetime, timedelta
from pathlib import Path

import db

EXPORT_DIR = Path("data/Spotify Extended Streaming History")


def load_export_entries():
    entries = []
    for file in sorted(EXPORT_DIR.glob("Streaming_History_Audio_*.json")):
        entries.extend(json.loads(file.read_text()))
    return entries


def to_int_or_none(value):
    if value is None:
        return None
    return int(value)


def parse_export_entry(entry):
    ended_at = datetime.fromisoformat(entry["ts"])
    started_at = ended_at - timedelta(milliseconds=entry["ms_played"])
    track_id = entry["spotify_track_uri"].split(":")[-1]

    track_row = {
        "track_id": track_id,
        "name": entry["master_metadata_track_name"],
        "album_name": entry["master_metadata_album_album_name"],
        "album_artist_name": entry["master_metadata_album_artist_name"],
    }

    play_row = {
        "played_at": started_at.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "track_id": track_id,
        "ms_played": entry["ms_played"],
        "reason_start": entry["reason_start"],
        "reason_end": entry["reason_end"],
        "skipped": to_int_or_none(entry["skipped"]),
        "shuffle": to_int_or_none(entry["shuffle"]),
        "platform": entry["platform"],
        "source": "export",
    }

    return {"track": track_row, "play": play_row}


def run_import():
    db.init_db()
    entries = load_export_entries()
    conn = db.get_connection()
    new_count = 0
    skipped_count = 0

    with conn:
        for entry in entries:
            if not entry["spotify_track_uri"] or not entry["master_metadata_track_name"]:
                skipped_count += 1
                continue
            if db.save_export_play(conn, parse_export_entry(entry)):
                new_count += 1

    conn.close()
    return len(entries), new_count, skipped_count

if __name__ == "__main__":
    total, new, skipped = run_import()
    print(f"entries: {total}, saved {new} new plays, skipped {skipped} non-music entries")