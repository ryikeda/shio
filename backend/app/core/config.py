from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo layout: <repo>/backend/app/core/config.py → default DB lives at <repo>/data/shio.db
_DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "data" / "shio.db"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Shio API"
    api_prefix: str = "/api"
    database_url: str = f"sqlite:///{_DEFAULT_DB_PATH}"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3001"]

    # Google OAuth (Sign-In + Calendar consent). Unset in dev until configured.
    google_client_id: str | None = None
    google_client_secret: str | None = None
    oauth_redirect_url: str | None = None  # e.g. https://shio.<domain>/api/auth/google/callback

    # Sessions & secrets
    session_secret: str | None = None
    token_encryption_key: str | None = None  # Fernet key, for refresh tokens at rest
    app_base_url: str = "http://localhost:5173"  # used for redirects after login, invite links

    google_oauth_scopes: list[str] = [
        "openid",
        "email",
        "profile",
        "https://www.googleapis.com/auth/calendar.app.created",
    ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
