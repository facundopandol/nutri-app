from pydantic import BaseModel, Field, model_validator


class FoodResponse(BaseModel):
    id: int
    name: str
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    unit_label: str | None = None
    grams_per_unit: float | None = None
    source: str
    external_id: str | None = None
    reference_url: str | None = None

    model_config = {"from_attributes": True}


class MacroCalculation(BaseModel):
    food_id: int
    food_name: str
    grams_consumed: float
    units_consumed: float | None = None
    unit_label: str | None = None
    grams_per_unit: float | None = None
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    protein_per_unit: float | None = None
    carbs_per_unit: float | None = None
    fat_per_unit: float | None = None
    protein_grams: float
    carb_grams: float
    fat_grams: float
    source: str


class MacroCalculationRequest(BaseModel):
    food_id: int
    grams_consumed: float | None = Field(default=None, gt=0, le=5000)
    units_consumed: float | None = Field(default=None, gt=0, le=100)

    @model_validator(mode="after")
    def validate_quantity(self):
        if self.grams_consumed is None and self.units_consumed is None:
            raise ValueError("Indicá units_consumed o grams_consumed")
        return self


class UsdaSearchResult(BaseModel):
    fdc_id: str
    name: str
    protein_per_100g: float | None = None
    carbs_per_100g: float | None = None
    fat_per_100g: float | None = None
    data_type: str | None = None


class FoodImportRequest(BaseModel):
    fdc_id: str
