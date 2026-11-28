from pydantic import BaseModel, Field

from app.models.household import DEFAULT_HOUSEHOLD_SETTINGS


class HouseholdSettings(BaseModel):
    default_servings: int = DEFAULT_HOUSEHOLD_SETTINGS["default_servings"]
    dinner_time: str = DEFAULT_HOUSEHOLD_SETTINGS["dinner_time"]
    shopping_day: str = DEFAULT_HOUSEHOLD_SETTINGS["shopping_day"]
    shopping_time: str = DEFAULT_HOUSEHOLD_SETTINGS["shopping_time"]
    topup_day: str = DEFAULT_HOUSEHOLD_SETTINGS["topup_day"]
    stores: list[str] = Field(default_factory=lambda: list(DEFAULT_HOUSEHOLD_SETTINGS["stores"]))


class HouseholdSettingsUpdate(BaseModel):
    default_servings: int | None = None
    dinner_time: str | None = None
    shopping_day: str | None = None
    shopping_time: str | None = None
    topup_day: str | None = None
    stores: list[str] | None = None


class HouseholdRead(BaseModel):
    id: int
    name: str
    settings: HouseholdSettings
