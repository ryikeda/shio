from datetime import datetime

from pydantic import BaseModel, EmailStr


class InviteCreate(BaseModel):
    email: EmailStr


class InviteRead(BaseModel):
    id: int
    email: str
    token: str
    expires_at: datetime
    accepted_at: datetime | None

    model_config = {"from_attributes": True}


class InviteCreateResult(BaseModel):
    invite: InviteRead
    invite_link: str
