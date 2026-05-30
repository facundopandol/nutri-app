from sqlalchemy.orm import Session

from app.models.food import Food
from app.services import usda_service


def calculate_nutrient(nutrient_per_100g: float, grams_consumed: float) -> float:
    return round(nutrient_per_100g * grams_consumed / 100, 1)


def calculate_protein(protein_per_100g: float, grams_consumed: float) -> float:
    return calculate_nutrient(protein_per_100g, grams_consumed)


def calculate_carbs(carbs_per_100g: float, grams_consumed: float) -> float:
    return calculate_nutrient(carbs_per_100g, grams_consumed)


def calculate_fat(fat_per_100g: float, grams_consumed: float) -> float:
    return calculate_nutrient(fat_per_100g, grams_consumed)


def calculate_calories(protein_grams: float, carb_grams: float, fat_grams: float) -> float:
    return round(protein_grams * 4 + carb_grams * 4 + fat_grams * 9, 1)


def protein_per_unit(food: Food) -> float | None:
    if not food.unit_label or not food.grams_per_unit:
        return None
    return calculate_protein(food.protein_per_100g, food.grams_per_unit)


def carbs_per_unit(food: Food) -> float | None:
    if not food.unit_label or not food.grams_per_unit:
        return None
    return calculate_carbs(food.carbs_per_100g, food.grams_per_unit)


def fat_per_unit(food: Food) -> float | None:
    if not food.unit_label or not food.grams_per_unit:
        return None
    return calculate_fat(food.fat_per_100g, food.grams_per_unit)


def has_units(food: Food) -> bool:
    return bool(food.unit_label and food.grams_per_unit)


def resolve_grams(food: Food, grams_consumed: float | None, units_consumed: float | None) -> float:
    if units_consumed is not None and has_units(food):
        return round(units_consumed * food.grams_per_unit, 1)
    if grams_consumed is not None:
        return grams_consumed
    raise ValueError("Indicá unidades o gramos")


def list_foods(db: Session, query: str = "", limit: int = 50) -> list[Food]:
    q = db.query(Food).order_by(Food.name)
    if query.strip():
        q = q.filter(Food.name.ilike(f"%{query.strip()}%"))
    return q.limit(limit).all()


def get_food(db: Session, food_id: int) -> Food | None:
    return db.query(Food).filter(Food.id == food_id).first()


def get_food_by_external_id(db: Session, external_id: str) -> Food | None:
    return db.query(Food).filter(Food.external_id == external_id).first()


def _format_quantity(value: float) -> str | int | float:
    return int(value) if value == int(value) else value


UNIT_PLURALS = {
    "unidad": "unidades",
    "rebanada": "rebanadas",
    "cucharada": "cucharadas",
    "porción": "porciones",
    "pote": "potes",
    "puñado": "puñados",
    "scoop": "scoops",
}


def _pluralize_unit(label: str, count: float) -> str:
    if count == 1:
        return label
    return UNIT_PLURALS.get(label, f"{label}s")


def build_meal_name(
    food: Food,
    grams_consumed: float,
    units_consumed: float | None = None,
) -> str:
    if units_consumed is not None and has_units(food):
        qty = _format_quantity(units_consumed)
        label = _pluralize_unit(food.unit_label, units_consumed)
        return f"{qty} {label} de {food.name}"
    grams_label = _format_quantity(grams_consumed)
    return f"{grams_label} g de {food.name}"


def preview_macros(
    db: Session,
    food_id: int,
    grams_consumed: float | None = None,
    units_consumed: float | None = None,
) -> dict:
    food = get_food(db, food_id)
    if not food:
        raise ValueError("Alimento no encontrado")
    grams = resolve_grams(food, grams_consumed, units_consumed)
    units = units_consumed
    if units is None and has_units(food) and grams_consumed is not None:
        units = round(grams_consumed / food.grams_per_unit, 2)
    return {
        "food_id": food.id,
        "food_name": food.name,
        "grams_consumed": grams,
        "units_consumed": units,
        "unit_label": food.unit_label,
        "grams_per_unit": food.grams_per_unit,
        "protein_per_100g": food.protein_per_100g,
        "carbs_per_100g": food.carbs_per_100g,
        "fat_per_100g": food.fat_per_100g,
        "protein_per_unit": protein_per_unit(food),
        "carbs_per_unit": carbs_per_unit(food),
        "fat_per_unit": fat_per_unit(food),
        "protein_grams": calculate_protein(food.protein_per_100g, grams),
        "carb_grams": calculate_carbs(food.carbs_per_100g, grams),
        "fat_grams": calculate_fat(food.fat_per_100g, grams),
        "calories": calculate_calories(
            calculate_protein(food.protein_per_100g, grams),
            calculate_carbs(food.carbs_per_100g, grams),
            calculate_fat(food.fat_per_100g, grams),
        ),
        "source": food.source,
    }


async def import_from_usda(db: Session, fdc_id: str) -> Food:
    existing = get_food_by_external_id(db, fdc_id)
    if existing:
        return existing

    data = await usda_service.fetch_usda_food(fdc_id)
    food = Food(**data)
    db.add(food)
    db.commit()
    db.refresh(food)
    return food
