from __future__ import annotations

from typing import Dict

import httpx

from ..observability import observe

_GEO = "https://geocoding-api.open-meteo.com/v1/search"
_FORECAST = "https://api.open-meteo.com/v1/forecast"


@observe("get_weather")
def get_weather(city: str) -> Dict[str, object]:
    with httpx.Client(timeout=10) as client:
        geo = client.get(_GEO, params={"name": city, "count": 1}).json()
        results = geo.get("results") or []
        if not results:
            return {"city": city, "error": "unknown city"}
        loc = results[0]
        fc = client.get(
            _FORECAST,
            params={
                "latitude": loc["latitude"],
                "longitude": loc["longitude"],
                "current": "temperature_2m,weather_code",
            },
        ).json()
        current = fc.get("current") or {}
    return {
        "city": loc.get("name", city),
        "temperature_c": current.get("temperature_2m"),
        "weather_code": current.get("weather_code"),
    }
