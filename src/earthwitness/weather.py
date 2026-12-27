import asyncio
import time

import httpx

from .cities import City
from .schemas import Weather


URL = "https://api.open-meteo.com/v1/forecast"
CACHE_SECONDS = 600

_cache: dict[tuple[float, float], tuple[float, Weather]] = {}
_lock = asyncio.Lock()


class WeatherUnavailable(Exception):
    pass


def describe(code: int) -> str:
    if code == 0:
        return "clear sky"
    if code == 1:
        return "mainly clear"
    if code == 2:
        return "partly cloudy"
    if code == 3:
        return "overcast"
    if code in (45, 48):
        return "fog"
    if code in (51, 53, 55):
        return "drizzle"
    if code in (56, 57):
        return "freezing drizzle"
    if code in (61, 63, 65):
        return "rain"
    if code in (66, 67):
        return "freezing rain"
    if code in (71, 73, 75, 77):
        return "snow"
    if code in (80, 81, 82):
        return "rain showers"
    if code in (85, 86):
        return "snow showers"
    if code == 95:
        return "thunderstorm"
    if code in (96, 99):
        return "thunderstorm with hail"
    return "conditions unavailable"


def parse_weather(payload: dict) -> Weather:
    current = payload["current"]
    daily = payload.get("daily") or {}

    def local_time(key: str) -> str | None:
        values = daily.get(key) or []
        if not values or not values[0]:
            return None
        return str(values[0]).split("T")[-1]

    return Weather(
        time=str(current["time"]).split("T")[-1],
        temperature_c=current["temperature_2m"],
        humidity_percent=current["relative_humidity_2m"],
        wind_kmh=current["wind_speed_10m"],
        conditions=describe(int(current["weather_code"])),
        is_day=bool(current["is_day"]),
        sunrise=local_time("sunrise"),
        sunset=local_time("sunset"),
    )


async def fetch_weather(city: City) -> Weather:
    params = {
        "latitude": city.lat,
        "longitude": city.lon,
        "current": (
            "temperature_2m,relative_humidity_2m,"
            "weather_code,wind_speed_10m,is_day"
        ),
        "daily": "sunrise,sunset",
        "timezone": "auto",
        "forecast_days": 1,
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(URL, params=params)
            response.raise_for_status()
            return parse_weather(response.json())
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
        raise WeatherUnavailable("Live weather is unavailable.") from exc


async def get_weather(city: City) -> Weather:
    key = (city.lat, city.lon)

    async with _lock:
        cached = _cache.get(key)
        if cached and time.monotonic() - cached[0] < CACHE_SECONDS:
            return cached[1]

        weather = await fetch_weather(city)
        _cache[key] = (time.monotonic(), weather)
        return weather
