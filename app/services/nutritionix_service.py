"""Nutritionix service — natural-language food search and nutrient lookup."""
import requests
from flask import current_app

from app.extensions import cache

BASE_URL = "https://trackapi.nutritionix.com/v2"
TIMEOUT_SECONDS = 5


class NutritionixError(Exception):
    pass


def _headers():
    return {
        "x-app-id": current_app.config["NUTRITIONIX_APP_ID"],
        "x-app-key": current_app.config["NUTRITIONIX_API_KEY"],
        "Content-Type": "application/json",
    }


def natural_language_lookup(query):
    """
    Takes free text like '2 eggs and a slice of toast' and returns a list
    of structured food items with calories/macros. Not cached — every
    query is effectively unique user input.
    """
    try:
        resp = requests.post(
            f"{BASE_URL}/natural/nutrients",
            headers=_headers(),
            json={"query": query},
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        current_app.logger.warning(f"Nutritionix lookup failed for '{query}': {exc}")
        raise NutritionixError("Could not reach nutrition database. Try again shortly.") from exc

    data = resp.json()
    return [
        {
            "food_name": food.get("food_name"),
            "nutritionix_food_id": food.get("ndb_no") or food.get("tag_id"),
            "calories": food.get("nf_calories"),
            "protein_g": food.get("nf_protein"),
            "carbs_g": food.get("nf_total_carbohydrate"),
            "fat_g": food.get("nf_total_fat"),
        }
        for food in data.get("foods", [])
    ]


@cache.memoize(timeout=1800)  # Autocomplete suggestions can be cached briefly
def search_food_instant(query):
    try:
        resp = requests.get(
            f"{BASE_URL}/search/instant",
            headers=_headers(),
            params={"query": query},
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        current_app.logger.warning(f"Nutritionix instant search failed for '{query}': {exc}")
        raise NutritionixError("Could not reach nutrition database. Try again shortly.") from exc

    return resp.json().get("common", [])
