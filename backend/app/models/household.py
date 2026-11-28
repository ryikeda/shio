from datetime import datetime

from sqlalchemy import JSON, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.time import utcnow
from app.db.base import Base

DEFAULT_HOUSEHOLD_SETTINGS = {
    "default_servings": 4,
    "dinner_time": "18:30",
    "shopping_day": "mon",
    "shopping_time": "10:00",
    "topup_day": "wed",
    "stores": ["AEON", "Gyomu Super", "OK", "Costco", "Ito-Yokado", "Other"],
}


class Household(Base):
    __tablename__ = "households"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    settings_json: Mapped[dict] = mapped_column(JSON, default=lambda: dict(DEFAULT_HOUSEHOLD_SETTINGS))

    users: Mapped[list["User"]] = relationship(back_populates="household")  # noqa: F821
