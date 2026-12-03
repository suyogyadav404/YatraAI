from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from app.prompts import BUDGET_STAYS_SYSTEM_PROMPT
from app.schemas import AgentTrace
from app.state import TravelState
from app.tools.forex import convert_inr_rate
from app.tools.stays import find_nearby_stays


def make_budget_stays_node(llm: BaseChatModel):
    async def budget_stays_node(state: TravelState) -> dict:
        req = state["req"]
        geo = state["geo"]
        country = geo.get("country") or req.destination

        stays = await find_nearby_stays(geo["latitude"], geo["longitude"], radius_m=5000)
        fx_info = None
        tools_used = ["find_nearby_stays"]

        if country.lower() != "india":
            fx_info = await convert_inr_rate("USD", amount_inr=float(req.budget_inr))
            tools_used.append("convert_inr_rate")

        resp = await llm.ainvoke(
            [
                SystemMessage(content=BUDGET_STAYS_SYSTEM_PROMPT),
                HumanMessage(
                    content=(
                        f"Origin: {req.origin_city} -> Destination: {req.destination} ({country}), "
                        f"Days: {req.days}, Total Budget: ₹{req.budget_inr}, "
                        f"Style: {req.travel_style}, Food: {req.food_pref}\n"
                        f"Stays data: {stays}\nINR FX reference: {fx_info}"
                    )
                ),
            ]
        )
        text = str(resp.content)
        return {
            "budget_stays_report": text,
            "traces": [
                AgentTrace(
                    agent="BudgetStaysNode",
                    tools_used=tools_used,
                    summary=text[:180] + "...",
                )
            ],
        }

    return budget_stays_node