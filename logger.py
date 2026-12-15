import spotify


def fetch_recent_plays():
    data = spotify.spotify_get("/me/player/recently-played", {"limit": 50})
    return data["items"]


if __name__ == "__main__":
    plays = fetch_recent_plays()
    print(f"Fetched {len(plays)} plays")

    for item in plays:
        track = item["track"]
        artists = ", ".join(a["name"] for a in track["artists"])
        print(item["played_at"], "|", track["name"], "-", artists)