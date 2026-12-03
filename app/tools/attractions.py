import httpx
from app.config import get_settings


async def _fallback_osm_landmarks(
    latitude: float, longitude: float, limit: int, timeout: float
) -> list[dict]:
    query = f"""
    [out:json][timeout:10];
    (
      node["tourism"~"attraction|museum|viewpoint|monument"](around:10000,{latitude},{longitude});
      way["tourism"~"attraction|museum|viewpoint|monument"](around:10000,{latitude},{longitude});
    );
    out center 20;
    """
    headers = {"User-Agent": "YatraAI-TravelPlanner/3.1 (https://example.com; dev@example.com)"}

    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            "https://overpass-api.de/api/interpreter",
            data={"data": query},
            headers=headers,
        )
        resp.raise_for_status()
        elements = resp.json().get("elements", [])

    landmarks: list[dict] = []
    seen: set[str] = set()
    for el in elements:
        name = el.get("tags", {}).get("name")
        if not name or name in seen:
            continue
        seen.add(name)
        landmarks.append({"title": name, "distance_m": None})
        if len(landmarks) >= limit:
            break
    return landmarks


async def find_nearby_landmarks(latitude: float, longitude: float, limit: int = 10) -> dict:
    settings = get_settings()
    clamped_limit = max(1, min(limit, 15))
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "geosearch",
        "gscoord": f"{latitude}|{longitude}",
        "gsradius": 10000,
        "gslimit": clamped_limit,
        "format": "json",
    }
    headers = {
        "User-Agent": "YatraAI-TravelPlanner/3.1 (https://example.com; dev@example.com)",
    }

    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            payload = resp.json()

        landmarks = [
            {"title": item["title"], "distance_m": item["dist"]}
            for item in payload.get("query", {}).get("geosearch", [])
        ]
        if landmarks:
            return {"landmarks": landmarks}
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code not in (403, 429, 502, 503, 504):
            raise

    fallback = await _fallback_osm_landmarks(
        latitude, longitude, clamped_limit, settings.http_timeout
    )
    return {"landmarks": fallback}