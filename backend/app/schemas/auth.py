from pydantic import BaseModel

from app.schemas.household import HouseholdRead
from app.schemas.user import UserRead


class Me(BaseModel):
    user: UserRead
    household: HouseholdRead
