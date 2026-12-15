import secrets
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse

import spotify

pending_logins = {}

app = FastAPI()


@app.exception_handler(spotify.NotLoggedInError)
async def not_logged_in_handler(request: Request, exc: spotify.NotLoggedInError):
    return JSONResponse(status_code=401, content={"detail": str(exc)})


@app.get("/")
def home():
    return {"message": "Welcome to Song4u"}


@app.get("/login")
def login():
    verifier, challenge = spotify.make_pkce_pair()
    state = secrets.token_urlsafe(16)
    pending_logins[state] = verifier

    params = {
        "response_type": "code",
        "client_id": spotify.CLIENT_ID,
        "scope": spotify.SCOPES,
        "redirect_uri": spotify.REDIRECT_URI,
        "state": state,
        "code_challenge_method": "S256",
        "code_challenge": challenge,
    }
    return RedirectResponse(f"{spotify.AUTH_URL}?{urlencode(params)}")


@app.get("/callback")
def callback(code: str | None = None, state: str | None = None, error: str | None = None):
    if error:
        raise HTTPException(400, f"Spotify returned an error: {error}")

    verifier = pending_logins.pop(state, None)
    if code is None or verifier is None:
        raise HTTPException(400, "Invalid or expired login. Try /login again.")

    spotify.exchange_code(code, verifier)
    return {"message": "Logged in!"}


@app.get("/top")
def top(time_range: str = "medium_term"):
    params = {"time_range": time_range, "limit": 20}

    artists = spotify.spotify_get("/me/top/artists", params)["items"]
    tracks = spotify.spotify_get("/me/top/tracks", params)["items"]

    return {
        "top_artists": [artist["name"] for artist in artists],
        "top_tracks": [
            f"{track['name']} - {', '.join(a['name'] for a in track['artists'])}"
            for track in tracks
        ],
    }