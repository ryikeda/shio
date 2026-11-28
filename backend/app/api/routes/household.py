import secrets
from datetime import timedelta

from fastapi import APIRouter, HTTPException

from app.api.deps import CurrentUser, DbSession
from app.core.config import get_settings
from app.core.time import utcnow
from app.models import Household, Invite
from app.schemas import (
    HouseholdRead,
    HouseholdSettings,
    HouseholdSettingsUpdate,
    InviteCreate,
    InviteCreateResult,
    InviteRead,
)

router = APIRouter(prefix="/household", tags=["household"])

INVITE_EXPIRY_DAYS = 7


def _household_read(household: Household) -> HouseholdRead:
    return HouseholdRead(
        id=household.id,
        name=household.name,
        settings=HouseholdSettings(**household.settings_json),
    )


@router.post("/invites", response_model=InviteCreateResult, status_code=201)
def create_invite(data: InviteCreate, current_user: CurrentUser, db: DbSession) -> InviteCreateResult:
    invite = Invite(
        household_id=current_user.household_id,
        email=str(data.email),
        token=secrets.token_urlsafe(24),
        expires_at=utcnow() + timedelta(days=INVITE_EXPIRY_DAYS),
    )
    db.add(invite)
    db.commit()
    db.refresh(invite)

    base_url = get_settings().app_base_url.rstrip("/")
    return InviteCreateResult(
        invite=InviteRead.model_validate(invite),
        invite_link=f"{base_url}/invite/{invite.token}",
    )


@router.post("/invites/{token}/accept", response_model=HouseholdRead)
def accept_invite(token: str, current_user: CurrentUser, db: DbSession) -> HouseholdRead:
    invite = db.query(Invite).filter(Invite.token == token).first()
    if not invite or invite.accepted_at is not None or invite.expires_at < utcnow():
        raise HTTPException(status_code=400, detail="Invite is invalid or expired")
    if invite.household_id != current_user.household_id:
        raise HTTPException(
            status_code=400,
            detail="This invite is for a different household than the one you're already in",
        )

    invite.accepted_at = utcnow()
    db.commit()

    return _household_read(current_user.household)


@router.patch("/settings", response_model=HouseholdRead)
def update_settings(data: HouseholdSettingsUpdate, current_user: CurrentUser, db: DbSession) -> HouseholdRead:
    household = current_user.household
    household.settings_json = {**household.settings_json, **data.model_dump(exclude_unset=True)}
    db.commit()
    db.refresh(household)
    return _household_read(household)
