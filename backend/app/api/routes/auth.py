import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from google.auth.exceptions import GoogleAuthError
from fastapi.responses import RedirectResponse

from app.api.deps import CurrentUser, DbSession
from app.core.config import get_settings
from app.core.time import utcnow
from app.core.security import (
    SESSION_COOKIE_NAME,
    SESSION_MAX_AGE_SECONDS,
    encrypt_refresh_token,
    read_oauth_state,
    sign_oauth_state,
    sign_session,
)
from app.models import Household, Invite, User
from app.schemas import HouseholdRead, HouseholdSettings, Me, UserRead
from app.services import google_oauth

router = APIRouter(tags=["auth"])


@router.get("/auth/google/login")
def google_login(invite_token: str | None = None) -> RedirectResponse:
    try:
        state = sign_oauth_state(invite_token)
        return RedirectResponse(google_oauth.build_authorization_url(state))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/auth/google/callback")
def google_callback(
    request: Request,
    db: DbSession,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> RedirectResponse:
    settings = get_settings()
    base_url = settings.app_base_url.rstrip("/")

    if error or not code or not state:
        return RedirectResponse(f"{base_url}/?auth_error=denied")

    invite_token = read_oauth_state(state)

    try:
        tokens = google_oauth.exchange_code_for_tokens(code)
        identity = google_oauth.verify_id_token(tokens.id_token)
    except (RuntimeError, httpx.HTTPError, ValueError, GoogleAuthError):
        return RedirectResponse(f"{base_url}/?auth_error=google_failed")

    user = db.query(User).filter(User.google_sub == identity.sub).first()
    redirect_path = "/"

    if user is None:
        invite = None
        if invite_token:
            invite = (
                db.query(Invite)
                .filter(Invite.token == invite_token, Invite.accepted_at.is_(None))
                .first()
            )
            if invite and invite.expires_at < utcnow():
                invite = None
            if invite and invite.email.lower() != identity.email.lower():
                invite = None  # email mismatch — fall back to a new household

        if invite:
            household_id = invite.household_id
            redirect_path = f"/invite/{invite.token}"
        else:
            household = Household(name=f"{identity.name}'s household")
            db.add(household)
            db.flush()
            household_id = household.id

        user = User(
            household_id=household_id,
            email=identity.email,
            name=identity.name,
            google_sub=identity.sub,
        )
        db.add(user)

    if tokens.refresh_token:
        user.google_refresh_token_enc = encrypt_refresh_token(tokens.refresh_token)

    db.commit()
    db.refresh(user)

    response = RedirectResponse(f"{base_url}{redirect_path}")
    response.set_cookie(
        SESSION_COOKIE_NAME,
        sign_session(user.id),
        max_age=SESSION_MAX_AGE_SECONDS,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
    )
    return response


@router.post("/auth/logout")
def logout(response: Response) -> dict:
    response.delete_cookie(SESSION_COOKIE_NAME)
    return {"ok": True}


@router.get("/me", response_model=Me)
def me(current_user: CurrentUser) -> Me:
    household = current_user.household
    return Me(
        user=UserRead.model_validate(current_user),
        household=HouseholdRead(
            id=household.id,
            name=household.name,
            settings=HouseholdSettings(**household.settings_json),
        ),
    )
