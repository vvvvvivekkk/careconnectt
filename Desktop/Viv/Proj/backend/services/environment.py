"""
Environment Service — Fetches/simulates environmental data
"""
import random
import httpx
from datetime import datetime
from config import WEATHER_API_KEY, USE_SIMULATED_ENV


# Cache for environmental data
_env_cache = {"data": None, "timestamp": None}
CACHE_TTL = 300  # 5 minutes


def _get_simulated_data(location: str = "Hyderabad") -> dict:
    """Generate realistic simulated environmental data."""
    hour = datetime.now().hour
    # Simulate temperature based on time of day
    base_temp = 28 if 10 <= hour <= 16 else 22
    temp = base_temp + random.uniform(-3, 5)

    return {
        "location": location,
        "temperature": round(temp, 1),
        "feels_like": round(temp + random.uniform(-2, 3), 1),
        "humidity": random.randint(40, 85),
        "pressure": random.randint(1008, 1020),
        "wind_speed": round(random.uniform(2, 15), 1),
        "uv_index": random.randint(1, 11) if 6 <= hour <= 18 else 0,
        "air_quality_index": random.randint(30, 200),
        "air_quality_label": "",
        "pollen_count": random.choice(["Low", "Moderate", "High", "Very High"]),
        "weather_condition": random.choice(["Clear", "Partly Cloudy", "Cloudy", "Light Rain", "Humid"]),
        "weather_icon": "☀️",
        "timestamp": datetime.now().isoformat(),
    }


def _classify_aqi(aqi: int) -> str:
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    return "Hazardous"


def _weather_icon(condition: str) -> str:
    icons = {
        "Clear": "☀️", "Partly Cloudy": "⛅", "Cloudy": "☁️",
        "Light Rain": "🌧️", "Rain": "🌧️", "Humid": "💧",
        "Thunderstorm": "⛈️", "Snow": "❄️", "Fog": "🌫️",
    }
    return icons.get(condition, "🌤️")


async def get_environmental_data(location: str = "Hyderabad") -> dict:
    """Get environmental data — real or simulated."""
    global _env_cache

    # Check cache
    if _env_cache["data"] and _env_cache["timestamp"]:
        elapsed = (datetime.now() - _env_cache["timestamp"]).seconds
        if elapsed < CACHE_TTL:
            return _env_cache["data"]

    if USE_SIMULATED_ENV:
        data = _get_simulated_data(location)
    else:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    "https://api.openweathermap.org/data/2.5/weather",
                    params={"q": location, "appid": WEATHER_API_KEY, "units": "metric"}
                )
                w = resp.json()
                data = {
                    "location": location,
                    "temperature": w["main"]["temp"],
                    "feels_like": w["main"]["feels_like"],
                    "humidity": w["main"]["humidity"],
                    "pressure": w["main"]["pressure"],
                    "wind_speed": w.get("wind", {}).get("speed", 0),
                    "uv_index": random.randint(1, 8),
                    "air_quality_index": random.randint(30, 180),
                    "air_quality_label": "",
                    "pollen_count": "Moderate",
                    "weather_condition": w["weather"][0]["main"],
                    "weather_icon": "",
                    "timestamp": datetime.now().isoformat(),
                }
        except Exception:
            data = _get_simulated_data(location)

    data["air_quality_label"] = _classify_aqi(data["air_quality_index"])
    data["weather_icon"] = _weather_icon(data["weather_condition"])

    _env_cache = {"data": data, "timestamp": datetime.now()}
    return data
