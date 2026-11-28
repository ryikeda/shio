from cryptography.fernet import Fernet
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.core.config import get_settings

SESSION_COOKIE_NAME = "shio_session"
SESSION_MAX_AGE_SECONDS = 60 * 60 * 24 * 30  # 30 days
OAUTH_STATE_MAX_AGE_SECONDS = 60 * 10  # 10 minutes, just long enough for the consent redirect


class AuthNotConfigured(RuntimeError):
    """Raised when an auth-dependent endpoint is hit without the required secrets set."""


def _require(value: str | None, name: str) -> str:
    if not value:
        raise AuthNotConfigured(f"{name} is not configured")
    return value


def _session_serializer() -> URLSafeTimedSerializer:
    settings = get_settings()
    secret = _require(settings.session_secret, "SESSION_SECRET")
    return URLSafeTimedSerializer(secret, salt="shio-session")


def _oauth_state_serializer() -> URLSafeTimedSerializer:
    settings = get_settings()
    secret = _require(settings.session_secret, "SESSION_SECRET")
    return URLSafeTimedSerializer(secret, salt="shio-oauth-state")


def sign_session(user_id: int) -> str:
    return _session_serializer().dumps({"user_id": user_id})


def read_session(cookie_value: str) -> int | None:
    try:
        data = _session_serializer().loads(cookie_value, max_age=SESSION_MAX_AGE_SECONDS)
    except (BadSignature, SignatureExpired):
        return None
    return data.get("user_id")


def sign_oauth_state(invite_token: str | None) -> str:
    return _oauth_state_serializer().dumps({"invite_token": invite_token})


def read_oauth_state(state: str) -> str | None:
    try:
        data = _oauth_state_serializer().loads(state, max_age=OAUTH_STATE_MAX_AGE_SECONDS)
    except (BadSignature, SignatureExpired):
        return None
    return data.get("invite_token")


def _fernet() -> Fernet:
    settings = get_settings()
    key = _require(settings.token_encryption_key, "TOKEN_ENCRYPTION_KEY")
    return Fernet(key.encode())


def encrypt_refresh_token(token: str) -> str:
    return _fernet().encrypt(token.encode()).decode()


def decrypt_refresh_token(token_enc: str) -> str:
    return _fernet().decrypt(token_enc.encode()).decode()
