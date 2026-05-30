from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Meal(Base):
    __tablename__ = "meals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    protein_grams: Mapped[float] = mapped_column(Float, nullable=False)
    carb_grams: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fat_grams: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    calories: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    food_id: Mapped[int | None] = mapped_column(ForeignKey("foods.id"), nullable=True)
    grams_consumed: Mapped[float | None] = mapped_column(Float, nullable=True)
    units_consumed: Mapped[float | None] = mapped_column(Float, nullable=True)
    meal_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
