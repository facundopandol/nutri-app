from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.suggestion import SuggestionsResponse
from app.services import meal_service, suggestion_service

router = APIRouter(prefix="/suggestions", tags=["suggestions"])


@router.get("", response_model=SuggestionsResponse)
def read_suggestions(
    meal_date: date = Query(default_factory=date.today, alias="date"),
    db: Session = Depends(get_db),
) -> SuggestionsResponse:
    summary = meal_service.get_daily_summary(db, meal_date)
    return SuggestionsResponse(
        protein=suggestion_service.get_protein_suggestions(db, summary.protein.remaining_grams),
        carbs=suggestion_service.get_carb_suggestions(db, summary.carbs.remaining_grams),
        fats=suggestion_service.get_fat_suggestions(db, summary.fats.remaining_grams),
    )
