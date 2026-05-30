from datetime import date
import calendar

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.meal import Meal
from app.schemas.meal import DailySummary, MacroTotals, MealCreate, MealUpdate, MonthlyHistoryResponse, MonthlyStats
from app.services import food_service
from app.services.goal_service import get_goals


def list_meals(db: Session, meal_date: date) -> list[Meal]:
    return (
        db.query(Meal)
        .filter(Meal.meal_date == meal_date)
        .order_by(Meal.created_at.desc())
        .all()
    )


def _resolve_meal_fields(
    db: Session, data: MealCreate
) -> tuple[str, float, float, float, int | None, float | None, float | None]:
    if data.food_id is not None and (
        data.grams_consumed is not None or data.units_consumed is not None
    ):
        food = food_service.get_food(db, data.food_id)
        if not food:
            raise HTTPException(status_code=404, detail="Alimento no encontrado")
        try:
            grams = food_service.resolve_grams(food, data.grams_consumed, data.units_consumed)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        protein_grams = food_service.calculate_protein(food.protein_per_100g, grams)
        carb_grams = food_service.calculate_carbs(food.carbs_per_100g, grams)
        fat_grams = food_service.calculate_fat(food.fat_per_100g, grams)
        name = food_service.build_meal_name(food, grams, data.units_consumed)
        return name, protein_grams, carb_grams, fat_grams, food.id, grams, data.units_consumed

    if data.name and data.protein_grams is not None:
        return (
            data.name.strip(),
            data.protein_grams,
            data.carb_grams or 0.0,
            data.fat_grams or 0.0,
            None,
            None,
            None,
        )

    raise HTTPException(
        status_code=400,
        detail="Indicá food_id + cantidad, o name + protein_grams",
    )


def create_meal(db: Session, data: MealCreate) -> Meal:
    name, protein_grams, carb_grams, fat_grams, food_id, grams_consumed, units_consumed = (
        _resolve_meal_fields(db, data)
    )
    meal = Meal(
        name=name,
        protein_grams=protein_grams,
        carb_grams=carb_grams,
        fat_grams=fat_grams,
        calories=food_service.calculate_calories(protein_grams, carb_grams, fat_grams),
        food_id=food_id,
        grams_consumed=grams_consumed,
        units_consumed=units_consumed,
        meal_date=data.meal_date or date.today(),
    )
    db.add(meal)
    db.commit()
    db.refresh(meal)
    return meal


def update_meal(db: Session, meal_id: int, data: MealUpdate) -> Meal | None:
    meal = db.query(Meal).filter(Meal.id == meal_id).first()
    if not meal:
        return None

    if data.food_id is not None and (
        data.grams_consumed is not None or data.units_consumed is not None
    ):
        food = food_service.get_food(db, data.food_id)
        if not food:
            raise HTTPException(status_code=404, detail="Alimento no encontrado")
        grams = food_service.resolve_grams(food, data.grams_consumed, data.units_consumed)
        meal.food_id = food.id
        meal.grams_consumed = grams
        meal.units_consumed = data.units_consumed
        meal.protein_grams = food_service.calculate_protein(food.protein_per_100g, grams)
        meal.carb_grams = food_service.calculate_carbs(food.carbs_per_100g, grams)
        meal.fat_grams = food_service.calculate_fat(food.fat_per_100g, grams)
        meal.name = food_service.build_meal_name(food, grams, data.units_consumed)
    else:
        if data.name is not None:
            meal.name = data.name.strip()
        if data.protein_grams is not None:
            meal.protein_grams = data.protein_grams
        if data.carb_grams is not None:
            meal.carb_grams = data.carb_grams
        if data.fat_grams is not None:
            meal.fat_grams = data.fat_grams

    meal.calories = food_service.calculate_calories(
        meal.protein_grams, meal.carb_grams, meal.fat_grams
    )

    db.commit()
    db.refresh(meal)
    return meal


def delete_meal(db: Session, meal_id: int) -> bool:
    meal = db.query(Meal).filter(Meal.id == meal_id).first()
    if not meal:
        return False
    db.delete(meal)
    db.commit()
    return True


def get_daily_summary(db: Session, meal_date: date) -> DailySummary:
    goals = get_goals(db, meal_date)
    meals = list_meals(db, meal_date)
    protein_consumed = sum(m.protein_grams for m in meals)
    carb_consumed = sum(m.carb_grams for m in meals)
    fat_consumed = sum(m.fat_grams for m in meals)
    calorie_goal = food_service.calculate_calories(
        goals.protein_grams, goals.carb_grams, goals.fat_grams
    )
    calorie_consumed = sum(m.calories for m in meals)
    return DailySummary(
        date=meal_date,
        protein=MacroTotals(
            goal_grams=goals.protein_grams,
            consumed_grams=round(protein_consumed, 1),
            remaining_grams=round(max(goals.protein_grams - protein_consumed, 0.0), 1),
        ),
        carbs=MacroTotals(
            goal_grams=goals.carb_grams,
            consumed_grams=round(carb_consumed, 1),
            remaining_grams=round(max(goals.carb_grams - carb_consumed, 0.0), 1),
        ),
        fats=MacroTotals(
            goal_grams=goals.fat_grams,
            consumed_grams=round(fat_consumed, 1),
            remaining_grams=round(max(goals.fat_grams - fat_consumed, 0.0), 1),
        ),
        calories=MacroTotals(
            goal_grams=calorie_goal,
            consumed_grams=round(calorie_consumed, 1),
            remaining_grams=round(max(calorie_goal - calorie_consumed, 0.0), 1),
        ),
    )


def _month_bounds(month_key: str) -> tuple[date, date]:
    try:
        year_str, month_str = month_key.split("-")
        year, month = int(year_str), int(month_str)
        if month < 1 or month > 12:
            raise ValueError
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Mes inválido. Usá formato YYYY-MM") from exc
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def _day_macros_met(summary: DailySummary) -> bool:
    return (
        summary.protein.remaining_grams <= 0.05
        and summary.carbs.remaining_grams <= 0.05
        and summary.fats.remaining_grams <= 0.05
    )


def get_monthly_history(db: Session, month_key: str) -> MonthlyHistoryResponse:
    start, end = _month_bounds(month_key)
    dates = [
        row[0]
        for row in db.query(Meal.meal_date)
        .filter(Meal.meal_date >= start, Meal.meal_date <= end)
        .distinct()
        .order_by(Meal.meal_date.desc())
        .all()
    ]
    days = [get_daily_summary(db, meal_date) for meal_date in dates]
    if not days:
        return MonthlyHistoryResponse(
            month_key=month_key,
            days=[],
            stats=MonthlyStats(
                days_logged=0,
                avg_protein=0.0,
                avg_carbs=0.0,
                avg_fats=0.0,
                avg_calories=0.0,
                days_all_macros_met=0,
            ),
        )

    total_p = sum(day.protein.consumed_grams for day in days)
    total_c = sum(day.carbs.consumed_grams for day in days)
    total_f = sum(day.fats.consumed_grams for day in days)
    total_kcal = sum(day.calories.consumed_grams for day in days)
    count = len(days)
    return MonthlyHistoryResponse(
        month_key=month_key,
        days=days,
        stats=MonthlyStats(
            days_logged=count,
            avg_protein=round(total_p / count, 1),
            avg_carbs=round(total_c / count, 1),
            avg_fats=round(total_f / count, 1),
            avg_calories=round(total_kcal / count, 1),
            days_all_macros_met=sum(1 for day in days if _day_macros_met(day)),
        ),
    )
