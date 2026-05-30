from datetime import date, datetime

from pydantic import BaseModel, Field, model_validator


class MacroTotals(BaseModel):
    goal_grams: float
    consumed_grams: float
    remaining_grams: float


class MealCreate(BaseModel):
    food_id: int | None = None
    grams_consumed: float | None = Field(default=None, gt=0, le=5000)
    units_consumed: float | None = Field(default=None, gt=0, le=100)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    protein_grams: float | None = Field(default=None, gt=0, le=500)
    carb_grams: float | None = Field(default=None, ge=0, le=500)
    fat_grams: float | None = Field(default=None, ge=0, le=500)
    meal_date: date | None = None

    @model_validator(mode="after")
    def validate_mode(self):
        has_catalog = self.food_id is not None and (
            self.grams_consumed is not None or self.units_consumed is not None
        )
        has_manual = self.name is not None and self.protein_grams is not None
        if not has_catalog and not has_manual:
            raise ValueError("Indicá food_id + cantidad, o name + protein_grams")
        return self


class MealUpdate(BaseModel):
    food_id: int | None = None
    grams_consumed: float | None = Field(default=None, gt=0, le=5000)
    units_consumed: float | None = Field(default=None, gt=0, le=100)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    protein_grams: float | None = Field(default=None, gt=0, le=500)
    carb_grams: float | None = Field(default=None, ge=0, le=500)
    fat_grams: float | None = Field(default=None, ge=0, le=500)


class MealResponse(BaseModel):
    id: int
    name: str
    protein_grams: float
    carb_grams: float
    fat_grams: float
    calories: float
    food_id: int | None = None
    grams_consumed: float | None = None
    units_consumed: float | None = None
    meal_date: date
    created_at: datetime

    model_config = {"from_attributes": True}


class DailySummary(BaseModel):
    date: date
    protein: MacroTotals
    carbs: MacroTotals
    fats: MacroTotals
    calories: MacroTotals


class MonthlyStats(BaseModel):
    days_logged: int
    avg_protein: float
    avg_carbs: float
    avg_fats: float
    avg_calories: float
    days_all_macros_met: int


class MonthlyHistoryResponse(BaseModel):
    month_key: str
    days: list[DailySummary]
    stats: MonthlyStats
