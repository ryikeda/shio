from pydantic import BaseModel


class UserRead(BaseModel):
    id: int
    household_id: int
    email: str
    name: str
    calendar_connected: bool

    model_config = {"from_attributes": True}
