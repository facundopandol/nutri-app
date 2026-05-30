from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.goal import GoalResponse, GoalUpdate
from app.services import goal_service

router = APIRouter(prefix="/goal", tags=["goal"])


from app.services.food_service import calculate_calories


def _to_response(snapshot: goal_service.GoalSnapshot) -> GoalResponse:
    return GoalResponse(
        protein_grams=snapshot.protein_grams,
        carb_grams=snapshot.carb_grams,
        fat_grams=snapshot.fat_grams,
        calories_goal=calculate_calories(
            snapshot.protein_grams, snapshot.carb_grams, snapshot.fat_grams
        ),
        month_key=snapshot.month_key,
        configured_month_key=snapshot.configured_month_key,
        is_inherited=snapshot.is_inherited,
        source_month_key=snapshot.source_month_key,
    )


@router.get("", response_model=GoalResponse)
def read_goal(
    meal_date: date = Query(default_factory=date.today, alias="date"),
    db: Session = Depends(get_db),
) -> GoalResponse:
    return _to_response(goal_service.get_goals(db, meal_date))


@router.put("", response_model=GoalResponse)
def update_goal(payload: GoalUpdate, db: Session = Depends(get_db)) -> GoalResponse:
    snapshot = goal_service.set_goals(
        db,
        payload.month_key,
        payload.protein_grams,
        payload.carb_grams,
        payload.fat_grams,
    )
    return _to_response(snapshot)
