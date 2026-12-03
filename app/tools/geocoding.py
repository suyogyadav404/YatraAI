import httpx
from app.config import get_settings


async def _geocode_open_meteo(city: str, timeout: float) -> dict | None:
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "en", "format": "json"}

    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        results = resp.json().get("results") or []

    if not results:
        return None

    top = results[0]
    country = top.get("country")
    admin1 = top.get("admin1")
    parts = [p for p in [top.get("name"), admin1, country] if p]

    return {
        "city": city,
        "display_name": ", ".join(parts) if parts else city,
        "country": country,
        "latitude": float(top["latitude"]),
        "longitude": float(top["longitude"]),
    }


async def geocode_city(city: str) -> dict:
    settings = get_settings()
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json", "limit": 1, "addressdetails": 1}
    headers = {
        "User-Agent": "YatraAI-TravelPlanner/3.1 (yatra-ai-app; local-dev)",
        "Referer": "http://127.0.0.1:8000/",
    }

    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            results = resp.json()

        if results:
            top = results[0]
            address = top.get("address", {})
            return {
                "city": city,
                "display_name": top.get("display_name"),
                "country": address.get("country"),
                "latitude": float(top["lat"]),
                "longitude": float(top["lon"]),
            }
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code not in (403, 429, 502, 503, 504):
            raise

    fallback = await _geocode_open_meteo(city, settings.http_timeout)
    if fallback:
        return fallback

    return {"error": f"Could not find coordinates for '{city}'."}