"""OpenWeather service — used for 'good day for an outdoor workout?' style features."""
import requests
from flask import current_app

from app.extensions import cache

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
TIMEOUT_SECONDS = 5


class WeatherError(Exception):
    pass


@cache.memoize(timeout=600)  # Weather is fine cached for 10 minutes
def get_current_weather(lat, lon, units="metric"):
    try:
        resp = requests.get(
            BASE_URL,
            params={
                "lat": lat,
                "lon": lon,
                "units": units,
                "appid": current_app.config["OPENWEATHER_API_KEY"],
            },
            timeout=TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        current_app.logger.warning(f"OpenWeather request failed: {exc}")
        raise WeatherError("Could not reach weather service. Try again shortly.") from exc

    data = resp.json()
    return {
        "temp": data.get("main", {}).get("temp"),
        "feels_like": data.get("main", {}).get("feels_like"),
        "condition": data.get("weather", [{}])[0].get("main"),
        "description": data.get("weather", [{}])[0].get("description"),
        "wind_speed": data.get("wind", {}).get("speed"),
    }
