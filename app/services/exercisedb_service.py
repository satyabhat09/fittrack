"""
ExerciseDB service.

All HTTP calls to ExerciseDB are isolated here. Routes/blueprints never call
`requests` directly — that keeps the integration swappable and testable, and
means a single retry/caching/error-handling policy applies everywhere it's used.
"""
import requests
from flask import current_app

from app.extensions import cache

BASE_URL = "https://exercisedb.p.rapidapi.com"
TIMEOUT_SECONDS = 5


class ExerciseDBError(Exception):
    """Raised when the ExerciseDB API fails or returns an unexpected shape."""


def _headers():
    return {
        "X-RapidAPI-Key": current_app.config["EXERCISEDB_API_KEY"],
        "X-RapidAPI-Host": current_app.config["EXERCISEDB_HOST"],
    }


@cache.memoize(timeout=3600)  # Exercise catalog rarely changes — cache 1 hour
def search_exercises(query, limit=20):
    """Search exercises by name. Returns a list of dicts: {id, name, target, equipment, gifUrl}."""
    try:
        resp = requests.get(
            f"{BASE_URL}/exercises/name/{query}",
            headers=_headers(),
            params={"limit": limit},
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        current_app.logger.warning(f"ExerciseDB search failed for '{query}': {exc}")
        raise ExerciseDBError("Could not reach exercise database. Try again shortly.") from exc

    data = resp.json()
    return [
        {
            "id": item.get("id"),
            "name": item.get("name"),
            "target": item.get("target"),
            "equipment": item.get("equipment"),
            "gif_url": item.get("gifUrl"),
        }
        for item in data
    ]


@cache.memoize(timeout=86400)  # Body-part list is essentially static — cache 1 day
def list_body_parts():
    try:
        resp = requests.get(
            f"{BASE_URL}/exercises/bodyPartList", headers=_headers(), timeout=TIMEOUT_SECONDS
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        current_app.logger.warning(f"ExerciseDB body part list failed: {exc}")
        raise ExerciseDBError("Could not reach exercise database. Try again shortly.") from exc

    return resp.json()
