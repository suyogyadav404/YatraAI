import httpx
from app.config import get_settings

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]


async def find_nearby_stays(latitude: float, longitude: float, radius_m: int = 5000) -> dict:
    settings = get_settings()
    query = f"""
    [out:json][timeout:10];
    (
      node["tourism"~"hotel|hostel|guest_house"](around:{radius_m},{latitude},{longitude});
      way["tourism"~"hotel|hostel|guest_house"](around:{radius_m},{latitude},{longitude});
    );
    out center 15;
    """
    headers = {
        "User-Agent": "YatraAI-TravelPlanner/3.1 (https://example.com; dev@example.com)",
    }

    last_error = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
                resp = await client.post(endpoint, data={"data": query}, headers=headers)
                resp.raise_for_status()
                elements = resp.json().get("elements", [])

            stays: list[dict] = []
            seen: set[str] = set()
            for el in elements:
                tags = el.get("tags", {})
                name = tags.get("name")
                if not name or name in seen:
                    continue
                seen.add(name)
                stays.append({
                    "name": name,
                    "type": tags.get("tourism", "stay"),
                })
                if len(stays) >= 10:
                    break

            return {"stays": stays}
        except (httpx.HTTPError, ValueError) as exc:
            last_error = str(exc)
            continue

    return {
        "stays": [],
        "note": f"Live OSM stay lookup temporarily unavailable ({last_error}). Suggest typical stays for this destination and budget.",
    }