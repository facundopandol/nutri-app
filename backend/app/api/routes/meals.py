from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.meal import DailySummary, MealCreate, MealResponse, MealUpdate, MonthlyHistoryResponse
from app.services import meal_service

router = APIRouter(prefix="/meals", tags=["meals"])


@router.get("", response_model=list[MealResponse])
def read_meals(
    meal_date: date = Query(default_factory=date.today, alias="date"),
    db: Session = Depends(get_db),
) -> list[MealResponse]:
    return meal_service.list_meals(db, meal_date)


@router.get("/summary", response_model=DailySummary)
def read_summary(
    meal_date: date = Query(default_factory=date.today, alias="date"),
    db: Session = Depends(get_db),
) -> DailySummary:
    return meal_service.get_daily_summary(db, meal_date)


@router.get("/history", response_model=MonthlyHistoryResponse)
def read_history(
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    db: Session = Depends(get_db),
) -> MonthlyHistoryResponse:
    return meal_service.get_monthly_history(db, month)


@router.post("", response_model=MealResponse, status_code=status.HTTP_201_CREATED)
def create_meal(payload: MealCreate, db: Session = Depends(get_db)) -> MealResponse:
    return meal_service.create_meal(db, payload)


@router.put("/{meal_id}", response_model=MealResponse)
def update_meal(
    meal_id: int, payload: MealUpdate, db: Session = Depends(get_db)
) -> MealResponse:
    meal = meal_service.update_meal(db, meal_id, payload)
    if not meal:
        raise HTTPException(status_code=404, detail="Comida no encontrada")
    return meal


@router.delete("/{meal_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_meal(meal_id: int, db: Session = Depends(get_db)) -> None:
    if not meal_service.delete_meal(db, meal_id):
        raise HTTPException(status_code=404, detail="Comida no encontrada")
