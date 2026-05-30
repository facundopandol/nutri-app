from pydantic import BaseModel, Field


class GoalUpdate(BaseModel):
    month_key: str = Field(min_length=7, max_length=7, pattern=r"^\d{4}-\d{2}$")
    protein_grams: float | None = Field(default=None, gt=0, le=1000)
    carb_grams: float | None = Field(default=None, gt=0, le=2000)
    fat_grams: float | None = Field(default=None, gt=0, le=1000)


class GoalResponse(BaseModel):
    protein_grams: float
    carb_grams: float
    fat_grams: float
    calories_goal: float
    month_key: str
    configured_month_key: str | None = None
    is_inherited: bool = False
    source_month_key: str | None = None
