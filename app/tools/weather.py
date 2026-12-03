import httpx
from app.config import get_settings


async def get_weather_forecast(latitude: float, longitude: float, days: int = 4) -> dict:
    settings = get_settings()
    clamped_days = max(1, min(days, 14))
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "forecast_days": clamped_days,
        "timezone": "auto",
    }

    async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    daily = data.get("daily", {})
    return {
        "timezone": data.get("timezone"),
        "dates": daily.get("time", []),
        "temp_max_c": daily.get("temperature_2m_max", []),
        "temp_min_c": daily.get("temperature_2m_min", []),
        "precipitation_mm": daily.get("precipitation_sum", []),
    }