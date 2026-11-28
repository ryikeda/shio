from urllib.parse import urlencode

import httpx
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2 import id_token as google_id_token

from app.core.config import get_settings

AUTHORIZATION_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"


class GoogleTokens:
    def __init__(self, data: dict):
        self.access_token: str = data["access_token"]
        self.refresh_token: str | None = data.get("refresh_token")
        self.id_token: str = data["id_token"]
        self.expires_in: int = data.get("expires_in", 0)
        self.scope: str = data.get("scope", "")


class GoogleIdentity:
    def __init__(self, claims: dict):
        self.sub: str = claims["sub"]
        self.email: str = claims["email"]
        self.name: str = claims.get("name", claims["email"])


def build_authorization_url(state: str) -> str:
    settings = get_settings()
    client_id = settings.google_client_id
    redirect_uri = settings.oauth_redirect_url
    if not client_id or not redirect_uri:
        raise RuntimeError("GOOGLE_CLIENT_ID / OAUTH_REDIRECT_URL are not configured")

    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(settings.google_oauth_scopes),
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"{AUTHORIZATION_ENDPOINT}?{urlencode(params)}"


def exchange_code_for_tokens(code: str) -> GoogleTokens:
    settings = get_settings()
    client_id = settings.google_client_id
    client_secret = settings.google_client_secret
    redirect_uri = settings.oauth_redirect_url
    if not client_id or not client_secret or not redirect_uri:
        raise RuntimeError("Google OAuth client is not configured")

    response = httpx.post(
        TOKEN_ENDPOINT,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
        },
        timeout=10.0,
    )
    response.raise_for_status()
    return GoogleTokens(response.json())


def verify_id_token(id_token_str: str) -> GoogleIdentity:
    settings = get_settings()
    claims = google_id_token.verify_oauth2_token(
        id_token_str, GoogleAuthRequest(), audience=settings.google_client_id
    )
    return GoogleIdentity(claims)
