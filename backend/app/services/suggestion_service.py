from sqlalchemy.orm import Session

from app.models.food import Food
from app.schemas.suggestion import FoodSuggestion
from app.services.food_service import has_units


def _build_suggestion(
    food: Food,
    remaining: float,
    nutrient_per_100g: float,
    total_field: str,
) -> FoodSuggestion | None:
    if nutrient_per_100g <= 0 or remaining <= 0:
        return None
    suggested_grams = round(remaining * 100 / nutrient_per_100g, 0)
    if suggested_grams <= 0:
        return None
    total = round(nutrient_per_100g * suggested_grams / 100, 1)
    suggested_units = None
    if has_units(food):
        suggested_units = round(suggested_grams / food.grams_per_unit, 1)
    return FoodSuggestion(
        food_id=food.id,
        name=food.name,
        protein_per_100g=food.protein_per_100g,
        carbs_per_100g=food.carbs_per_100g,
        fat_per_100g=food.fat_per_100g,
        unit_label=food.unit_label,
        grams_per_unit=food.grams_per_unit,
        suggested_grams=suggested_grams,
        suggested_units=suggested_units,
        total_protein=total if total_field == "protein" else round(
            food.protein_per_100g * suggested_grams / 100, 1
        ),
        total_carbs=total if total_field == "carbs" else round(
            food.carbs_per_100g * suggested_grams / 100, 1
        ),
        total_fat=total if total_field == "fat" else round(
            food.fat_per_100g * suggested_grams / 100, 1
        ),
        source=food.source,
        reference_url=food.reference_url,
    )


def get_protein_suggestions(db: Session, remaining_grams: float, limit: int = 5) -> list[FoodSuggestion]:
    if remaining_grams <= 0:
        return []
    foods = db.query(Food).filter(Food.protein_per_100g > 0).all()
    suggestions = [
        s
        for food in foods
        if (s := _build_suggestion(food, remaining_grams, food.protein_per_100g, "protein"))
    ]
    suggestions.sort(key=lambda s: abs((s.total_protein or 0) - remaining_grams))
    return suggestions[:limit]


def get_carb_suggestions(db: Session, remaining_grams: float, limit: int = 5) -> list[FoodSuggestion]:
    if remaining_grams <= 0:
        return []
    foods = db.query(Food).filter(Food.carbs_per_100g > 0).order_by(Food.carbs_per_100g.desc()).all()
    suggestions = [
        s
        for food in foods
        if (s := _build_suggestion(food, remaining_grams, food.carbs_per_100g, "carbs"))
    ]
    suggestions.sort(key=lambda s: abs((s.total_carbs or 0) - remaining_grams))
    return suggestions[:limit]


def get_fat_suggestions(db: Session, remaining_grams: float, limit: int = 5) -> list[FoodSuggestion]:
    if remaining_grams <= 0:
        return []
    foods = db.query(Food).filter(Food.fat_per_100g > 0).order_by(Food.fat_per_100g.desc()).all()
    suggestions = [
        s
        for food in foods
        if (s := _build_suggestion(food, remaining_grams, food.fat_per_100g, "fat"))
    ]
    suggestions.sort(key=lambda s: abs((s.total_fat or 0) - remaining_grams))
    return suggestions[:limit]
