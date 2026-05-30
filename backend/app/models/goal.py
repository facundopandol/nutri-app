from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DailyGoal(Base):
    __tablename__ = "daily_goals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    month_key: Mapped[str | None] = mapped_column(String(7), nullable=True, unique=True, index=True)
    protein_grams: Mapped[float] = mapped_column(Float, nullable=False)
    carb_grams: Mapped[float] = mapped_column(Float, nullable=False, default=250.0)
    fat_grams: Mapped[float] = mapped_column(Float, nullable=False, default=65.0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
