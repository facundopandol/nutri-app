from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.food import (
    FoodImportRequest,
    FoodResponse,
    MacroCalculation,
    MacroCalculationRequest,
    UsdaSearchResult,
)
from app.services import food_service, usda_service

router = APIRouter(prefix="/foods", tags=["foods"])


@router.get("", response_model=list[FoodResponse])
def read_foods(
    q: str = Query(default=""),
    limit: int = Query(default=50, le=100),
    db: Session = Depends(get_db),
) -> list[FoodResponse]:
    return food_service.list_foods(db, q, limit)


@router.post("/calculate", response_model=MacroCalculation)
def calculate_macros(
    payload: MacroCalculationRequest, db: Session = Depends(get_db)
) -> MacroCalculation:
    try:
        result = food_service.preview_macros(
            db, payload.food_id, payload.grams_consumed, payload.units_consumed
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return MacroCalculation(**result)


@router.get("/search/usda", response_model=list[UsdaSearchResult])
async def search_usda(q: str = Query(min_length=2)) -> list[UsdaSearchResult]:
    try:
        results = await usda_service.search_usda(q)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Error al consultar USDA") from exc
    return [UsdaSearchResult(**item) for item in results]


@router.post("/import", response_model=FoodResponse)
async def import_food(payload: FoodImportRequest, db: Session = Depends(get_db)) -> FoodResponse:
    try:
        food = await food_service.import_from_usda(db, payload.fdc_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Error al importar desde USDA") from exc
    return food


@router.get("/{food_id}", response_model=FoodResponse)
def read_food(food_id: int, db: Session = Depends(get_db)) -> FoodResponse:
    food = food_service.get_food(db, food_id)
    if not food:
        raise HTTPException(status_code=404, detail="Alimento no encontrado")
    return food
