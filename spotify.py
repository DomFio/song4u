import base64
import hashlib
import json
import os
import secrets
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv()

# MOVED: settings
CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
REDIRECT_URI = "http://127.0.0.1:8000/callback"
SCOPES = "user-top-read user-read-recently-played"
AUTH_URL = "https://accounts.spotify.com/authorize"
TOKEN_URL = "https://accounts.spotify.com/api/token"
API_BASE = "https://api.spotify.com/v1"
TOKEN_FILE = Path("token.json")

token_info = {}  # MOVED


# NEW
class NotLoggedInError(Exception):
    pass


# MOVED (unchanged): make_pkce_pair, save_token, load_token, and the load_token() call
def make_pkce_pair():
    verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def save_token(data):
    token_info["access_token"] = data["access_token"]
    if "refresh_token" in data:
        token_info["refresh_token"] = data["refresh_token"]
    token_info["expires_at"] = time.time() + data["expires_in"] - 60
    TOKEN_FILE.write_text(json.dumps(token_info))


def load_token():
    if TOKEN_FILE.exists():
        token_info.update(json.loads(TOKEN_FILE.read_text()))


load_token()


# NEW: the token request that used to be inside /callback
def exchange_code(code, verifier):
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
    response.raise_for_status()
    save_token(response.json())


# CHANGED: raises NotLoggedInError instead of HTTPException
def get_access_token():
    if "access_token" not in token_info:
        raise NotLoggedInError("Not logged in. Go to /login first.")

    if time.time() >= token_info["expires_at"]:
        response = httpx.post(
            TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "refresh_token": token_info["refresh_token"],
                "client_id": CLIENT_ID,
            },
        )
        if response.status_code != 200:
            raise NotLoggedInError("Couldn't refresh login. Go to /login again.")
        save_token(response.json())

    return token_info["access_token"]


# CHANGED: uses raise_for_status instead of HTTPException
def spotify_get(path, params=None):
    headers = {"Authorization": f"Bearer {get_access_token()}"}
    response = httpx.get(f"{API_BASE}{path}", headers=headers, params=params)
    response.raise_for_status()
    return response.json()