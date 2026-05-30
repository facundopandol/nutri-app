import httpx

from app.config import settings

USDA_BASE = "https://api.nal.usda.gov/fdc/v1"

NUTRIENT_MAP = {
    "protein": {"ids": {1003, 203}, "numbers": {"203"}, "names": {"protein"}},
    "carbs": {"ids": {1005, 205}, "numbers": {"205"}, "names": {"carbohydrate", "carbohydrate, by difference"}},
    "fat": {"ids": {1004, 204}, "numbers": {"204"}, "names": {"total lipid (fat)", "fat, total"}},
}


def _extract_nutrient_per_100g(food_data: dict, nutrient_key: str) -> float | None:
    config = NUTRIENT_MAP[nutrient_key]
    for nutrient in food_data.get("foodNutrients", []):
        nutrient_info = nutrient.get("nutrient") or {}
        nutrient_id = nutrient.get("nutrientId") or nutrient_info.get("id")
        nutrient_number = str(nutrient.get("nutrientNumber") or nutrient_info.get("number") or "")
        nutrient_name = (nutrient.get("nutrientName") or nutrient_info.get("name") or "").lower()

        is_match = (
            nutrient_id in config["ids"]
            or nutrient_number in config["numbers"]
            or nutrient_name in config["names"]
        )
        if not is_match:
            continue

        amount = nutrient.get("amount")
        if amount is None:
            amount = nutrient.get("value")
        if amount is not None:
            return round(float(amount), 1)
    return None


def _extract_protein_per_100g(food_data: dict) -> float | None:
    return _extract_nutrient_per_100g(food_data, "protein")


def _extract_carbs_per_100g(food_data: dict) -> float | None:
    return _extract_nutrient_per_100g(food_data, "carbs")


def _extract_fat_per_100g(food_data: dict) -> float | None:
    return _extract_nutrient_per_100g(food_data, "fat")


async def search_usda(query: str, page_size: int = 10) -> list[dict]:
    params = {
        "api_key": settings.usda_api_key,
        "query": query,
        "pageSize": page_size,
        "dataType": ["Foundation", "SR Legacy"],
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(f"{USDA_BASE}/foods/search", params=params)
        response.raise_for_status()
        data = response.json()

    results = []
    for item in data.get("foods", []):
        results.append(
            {
                "fdc_id": str(item.get("fdcId")),
                "name": item.get("description", "Sin nombre"),
                "protein_per_100g": _extract_protein_per_100g(item),
                "carbs_per_100g": _extract_carbs_per_100g(item),
                "fat_per_100g": _extract_fat_per_100g(item),
                "data_type": item.get("dataType"),
            }
        )
    return results


async def fetch_usda_food(fdc_id: str) -> dict:
    params = {"api_key": settings.usda_api_key}
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(f"{USDA_BASE}/food/{fdc_id}", params=params)
        response.raise_for_status()
        data = response.json()

    protein = _extract_protein_per_100g(data)
    carbs = _extract_carbs_per_100g(data) or 0.0
    fat = _extract_fat_per_100g(data) or 0.0
    if protein is None:
        raise ValueError("No se encontró proteína para este alimento en USDA")

    return {
        "name": data.get("description", "Sin nombre"),
        "protein_per_100g": protein,
        "carbs_per_100g": carbs,
        "fat_per_100g": fat,
        "source": "USDA FoodData Central",
        "external_id": str(fdc_id),
        "reference_url": f"https://fdc.nal.usda.gov/fdc-app.html#/food-details/{fdc_id}/nutrients",
    }
