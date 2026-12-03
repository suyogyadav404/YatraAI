import httpx
from app.config import get_settings


async def convert_inr_rate(target_currency: str, amount_inr: float = 10000.0) -> dict:
    settings = get_settings()
    code = target_currency.strip().upper()
    if code == "INR":
        return {"base": "INR", "target": "INR", "rate": 1.0, "converted_amount": amount_inr}

    url = "https://api.frankfurter.app/latest"
    params = {"from": "INR", "to": code, "amount": amount_inr}

    async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
        resp = await client.get(url, params=params)
        if resp.status_code != 200:
            return {"error": f"Exchange rate unavailable for '{code}'."}
        data = resp.json()

    converted = data.get("rates", {}).get(code)
    if converted is None:
        return {"error": f"Currency '{code}' not supported."}

    return {
        "base": "INR",
        "target": code,
        "amount_inr": amount_inr,
        "converted_amount": round(converted, 2),
        "rate_1_inr_to_target": round(converted / amount_inr, 6),
        "rate_1_target_to_inr": round(amount_inr / converted, 2),
    }