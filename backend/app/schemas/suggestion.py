from pydantic import BaseModel


class FoodSuggestion(BaseModel):
    food_id: int
    name: str
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    unit_label: str | None = None
    grams_per_unit: float | None = None
    suggested_grams: float
    suggested_units: float | None = None
    total_protein: float | None = None
    total_carbs: float | None = None
    total_fat: float | None = None
    source: str
    reference_url: str | None = None


class SuggestionsResponse(BaseModel):
    protein: list[FoodSuggestion]
    carbs: list[FoodSuggestion]
    fats: list[FoodSuggestion]
