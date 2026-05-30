import json
from pathlib import Path

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

SEED_PATH = Path(__file__).resolve().parent.parent / "data" / "foods_seed.json"

HARD_BOILED_EGG = {
    "name": "Huevo duro",
    "protein_per_100g": 12.6,
    "carbs_per_100g": 1.1,
    "fat_per_100g": 10.6,
    "unit_label": "unidad",
    "grams_per_unit": 50,
    "source": "USDA FoodData Central",
    "external_id": "173424",
    "reference_url": "https://fdc.nal.usda.gov/fdc-app.html#/food-details/173424/nutrients",
}


def run_migrations(engine: Engine) -> None:
    inspector = inspect(engine)
    if inspector.has_table("daily_goals"):
        columns = {col["name"] for col in inspector.get_columns("daily_goals")}
        with engine.begin() as conn:
            if "carb_grams" not in columns:
                conn.execute(text("ALTER TABLE daily_goals ADD COLUMN carb_grams FLOAT DEFAULT 250"))
            if "fat_grams" not in columns:
                conn.execute(text("ALTER TABLE daily_goals ADD COLUMN fat_grams FLOAT DEFAULT 65"))
            if "month_key" not in columns:
                conn.execute(text("ALTER TABLE daily_goals ADD COLUMN month_key VARCHAR(7)"))

    _migrate_monthly_goals(engine)

    if inspector.has_table("meals"):
        columns = {col["name"] for col in inspector.get_columns("meals")}
        with engine.begin() as conn:
            if "food_id" not in columns:
                conn.execute(text("ALTER TABLE meals ADD COLUMN food_id INTEGER"))
            if "grams_consumed" not in columns:
                conn.execute(text("ALTER TABLE meals ADD COLUMN grams_consumed FLOAT"))
            if "units_consumed" not in columns:
                conn.execute(text("ALTER TABLE meals ADD COLUMN units_consumed FLOAT"))
            if "carb_grams" not in columns:
                conn.execute(text("ALTER TABLE meals ADD COLUMN carb_grams FLOAT DEFAULT 0"))
            if "fat_grams" not in columns:
                conn.execute(text("ALTER TABLE meals ADD COLUMN fat_grams FLOAT DEFAULT 0"))
            if "calories" not in columns:
                conn.execute(text("ALTER TABLE meals ADD COLUMN calories FLOAT DEFAULT 0"))

    if inspector.has_table("foods"):
        columns = {col["name"] for col in inspector.get_columns("foods")}
        with engine.begin() as conn:
            if "unit_label" not in columns:
                conn.execute(text("ALTER TABLE foods ADD COLUMN unit_label VARCHAR(50)"))
            if "grams_per_unit" not in columns:
                conn.execute(text("ALTER TABLE foods ADD COLUMN grams_per_unit FLOAT"))
            if "carbs_per_100g" not in columns:
                conn.execute(text("ALTER TABLE foods ADD COLUMN carbs_per_100g FLOAT DEFAULT 0"))
            if "fat_per_100g" not in columns:
                conn.execute(text("ALTER TABLE foods ADD COLUMN fat_per_100g FLOAT DEFAULT 0"))

    _backfill_meal_carbs(engine)
    _backfill_meal_fats(engine)
    _backfill_meal_calories(engine)


def _migrate_monthly_goals(engine: Engine) -> None:
    from datetime import date

    from app.db.session import SessionLocal
    from app.models.goal import DailyGoal

    db = SessionLocal()
    try:
        current_month = date.today().strftime("%Y-%m")
        legacy = (
            db.query(DailyGoal)
            .filter(DailyGoal.month_key.is_(None))
            .order_by(DailyGoal.id.desc())
            .all()
        )
        if not legacy:
            return

        keeper = legacy[0]
        existing = db.query(DailyGoal).filter(DailyGoal.month_key == current_month).first()
        if existing:
            for row in legacy:
                if row.id != existing.id:
                    db.delete(row)
        else:
            keeper.month_key = current_month
            for row in legacy[1:]:
                db.delete(row)
        db.commit()
    finally:
        db.close()


def _load_seed_items() -> list[dict]:
    with SEED_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def _backfill_meal_carbs(engine: Engine) -> None:
    _backfill_meal_nutrient(engine, "carb_grams", "calculate_carbs", "carbs_per_100g")


def _backfill_meal_fats(engine: Engine) -> None:
    _backfill_meal_nutrient(engine, "fat_grams", "calculate_fat", "fat_per_100g")


def _backfill_meal_calories(engine: Engine) -> None:
    from app.db.session import SessionLocal
    from app.models.meal import Meal
    from app.services.food_service import calculate_calories

    db = SessionLocal()
    try:
        meals = db.query(Meal).all()
        changed = False
        for meal in meals:
            value = calculate_calories(meal.protein_grams, meal.carb_grams, meal.fat_grams)
            if meal.calories != value:
                meal.calories = value
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()


def _backfill_meal_nutrient(engine: Engine, meal_field: str, calc_fn: str, food_field: str) -> None:
    from app.db.session import SessionLocal
    from app.models.meal import Meal
    from app.services import food_service

    calculate = getattr(food_service, calc_fn)
    db = SessionLocal()
    try:
        meals = db.query(Meal).filter(Meal.food_id.isnot(None), Meal.grams_consumed.isnot(None)).all()
        changed = False
        for meal in meals:
            food = food_service.get_food(db, meal.food_id)
            if not food:
                continue
            grams = getattr(food, food_field)
            value = calculate(grams, meal.grams_consumed)
            if getattr(meal, meal_field) != value:
                setattr(meal, meal_field, value)
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()


def _replace_raw_egg(db) -> None:
    from app.models.food import Food
    from app.models.meal import Meal
    from app.services.food_service import build_meal_name

    raw_egg = db.query(Food).filter(Food.external_id == "748967").first()
    if not raw_egg:
        raw_egg = db.query(Food).filter(Food.name.ilike("%huevo%crudo%")).first()
    if not raw_egg:
        return

    hard_egg = db.query(Food).filter(Food.external_id == "173424").first()
    if hard_egg and hard_egg.id != raw_egg.id:
        meals = db.query(Meal).filter(Meal.food_id == raw_egg.id).all()
        for meal in meals:
            meal.food_id = hard_egg.id
            if meal.grams_consumed:
                meal.name = build_meal_name(hard_egg, meal.grams_consumed)
        db.delete(raw_egg)
    else:
        for key, value in HARD_BOILED_EGG.items():
            setattr(raw_egg, key, value)
        meals = db.query(Meal).filter(Meal.food_id == raw_egg.id).all()
        for meal in meals:
            if meal.grams_consumed:
                meal.name = build_meal_name(raw_egg, meal.grams_consumed)


def _dedupe_foods(db) -> None:
    from app.models.food import Food
    from app.models.meal import Meal

    seen: set[str] = set()
    for food in db.query(Food).order_by(Food.id).all():
        if not food.external_id:
            continue
        if food.external_id in seen:
            keeper = db.query(Food).filter(Food.external_id == food.external_id).order_by(Food.id).first()
            db.query(Meal).filter(Meal.food_id == food.id).update({"food_id": keeper.id})
            db.delete(food)
        else:
            seen.add(food.external_id)


def _remap_legacy_foods(db) -> None:
    """Migra comidas de productos genéricos reemplazados por marcas AR."""
    from app.models.food import Food
    from app.models.meal import Meal
    from app.services.food_service import build_meal_name

    replacements = {
        "ar-queso-untable": "ar-finlandia-clasico",
        "ar-pan-artesano": "ar-bimbo-artesano",
    }
    for old_id, new_id in replacements.items():
        old_food = db.query(Food).filter(Food.external_id == old_id).first()
        new_food = db.query(Food).filter(Food.external_id == new_id).first()
        if not old_food or not new_food or old_food.id == new_food.id:
            continue
        meals = db.query(Meal).filter(Meal.food_id == old_food.id).all()
        for meal in meals:
            meal.food_id = new_food.id
            if meal.grams_consumed:
                units = meal.units_consumed
                meal.name = build_meal_name(new_food, meal.grams_consumed, units)
        in_use = db.query(Meal.id).filter(Meal.food_id == old_food.id).first()
        if not in_use:
            db.delete(old_food)


def _refresh_catalog_meal_names(db) -> None:
    from app.models.food import Food
    from app.models.meal import Meal
    from app.services.food_service import build_meal_name

    meals = db.query(Meal).filter(Meal.food_id.isnot(None), Meal.grams_consumed.isnot(None)).all()
    for meal in meals:
        food = db.query(Food).filter(Food.id == meal.food_id).first()
        if not food:
            continue
        meal.name = build_meal_name(food, meal.grams_consumed, meal.units_consumed)


def _prune_legacy_foods(db) -> None:
    from app.models.food import Food
    from app.models.meal import Meal

    seed_ids = {item["external_id"] for item in _load_seed_items()}
    for food in db.query(Food).all():
        if food.external_id in seed_ids:
            continue
        in_use = db.query(Meal.id).filter(Meal.food_id == food.id).first()
        if not in_use:
            db.delete(food)


def seed_foods(engine: Engine) -> None:
    from app.db.session import SessionLocal
    from app.models.food import Food

    db = SessionLocal()
    try:
        items = _load_seed_items()
        if db.query(Food).count() == 0:
            for item in items:
                db.add(Food(**item))
        else:
            for item in items:
                existing = db.query(Food).filter(Food.external_id == item["external_id"]).first()
                if existing:
                    for key, value in item.items():
                        setattr(existing, key, value)
                else:
                    db.add(Food(**item))
            _replace_raw_egg(db)
            _dedupe_foods(db)
            _remap_legacy_foods(db)
            _prune_legacy_foods(db)
            _refresh_catalog_meal_names(db)
        db.commit()
    finally:
        db.close()
