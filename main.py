import os
import base64
import hashlib
import secrets
from urllib.parse import urlencode
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
REDIRECT_URI = "http://127.0.0.1:8000/callback"
SCOPES = "user-top-read user-read-recently-played"
AUTH_URL = "https://accounts.spotify.com/authorize"
TOKEN_URL = "https://accounts.spotify.com/api/token"
API_BASE = "https://api.spotify.com/v1"

pending_logins = {}
token_info = {}


def make_pkce_pair():
    verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def spotify_get(path, params=None):
    if "access_token" not in token_info:
        raise HTTPException(401, "Not logged in. Go to /login first.")

    headers = {"Authorization": f"Bearer {token_info['access_token']}"}
    response = httpx.get(f"{API_BASE}{path}", headers=headers, params=params)
    if response.status_code != 200:
        raise HTTPException(response.status_code, response.text)
    return response.json()


app = FastAPI()


@app.get("/")
def home():
    return {"message": "Welcome to Song4u"}


@app.get("/login")
def login():
    verifier, challenge = make_pkce_pair()
    state = secrets.token_urlsafe(16)
    pending_logins[state] = verifier

    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "scope": SCOPES,
        "redirect_uri": REDIRECT_URI,
        "state": state,
        "code_challenge_method": "S256",
        "code_challenge": challenge,
    }
    return RedirectResponse(f"{AUTH_URL}?{urlencode(params)}")


@app.get("/callback")
def callback(code: str | None = None, state: str | None = None, error: str | None = None):
    if error:
        raise HTTPException(400, f"Spotify returned an error: {error}")

    verifier = pending_logins.pop(state, None)
    if code is None or verifier is None:
        raise HTTPException(400, "Invalid or expired login. Try /login again.")

    response = httpx.post(
        TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": CLIENT_ID,
            "code_verifier": verifier,
        },
    )
    if response.status_code != 200:
        raise HTTPException(response.status_code, response.text)

    token_info.update(response.json())
    return {"message": "Logged in!", "expires_in": token_info["expires_in"]}


@app.get("/top")
def top(time_range: str = "medium_term"):
    params = {"time_range": time_range, "limit": 20}

    artists = spotify_get("/me/top/artists", params)["items"]
    tracks = spotify_get("/me/top/tracks", params)["items"]

    return {
        "top_artists": [artist["name"] for artist in artists],
        "top_tracks": [
            f"{track['name']} - {', '.join(a['name'] for a in track['artists'])}"
            for track in tracks
        ],
    }