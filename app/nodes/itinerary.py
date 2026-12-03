from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from app.prompts import ITINERARY_SYSTEM_PROMPT
from app.resilience import ainvoke_with_retry, compact_context_block, compact_weather
from app.schemas import AgentTrace
from app.state import TravelState


def make_itinerary_node(llm: BaseChatModel, fallback_llm: BaseChatModel | None = None):
    async def itinerary_node(state: TravelState) -> dict:
        req = state["req"]

        geo_block = compact_context_block("Geo", state.get("geo"), max_chars=250)
        weather_block = compact_context_block(
            "Weather", compact_weather(state.get("weather_report"), max_chars=450), max_chars=500
        )
        culture_block = compact_context_block(
            "Culture & Places", state.get("culture_report"), max_chars=1700
        )
        budget_block = compact_context_block(
            "Budget, Stays & Logistics", state.get("budget_stays_report"), max_chars=1700
        )

        resp = await ainvoke_with_retry(
            llm,
            [
                SystemMessage(content=ITINERARY_SYSTEM_PROMPT),
                HumanMessage(
                    content=(
                        f"From {req.origin_city} to {req.destination} for {req.days} days "
                        f"(₹{req.budget_inr}, {req.travel_style}, {req.food_pref}, {req.interests}).\n\n"
                        f"{geo_block}\n"
                        f"{weather_block}\n"
                        f"{culture_block}\n"
                        f"{budget_block}"
                    )
                ),
            ],
            fallback_llm=fallback_llm,
        )
        plan = str(resp.content)
        return {
            "final_plan": plan,
            "traces": [
                AgentTrace(
                    agent="ItineraryNode",
                    tools_used=[],
                    summary="Compiled final INR itinerary",
                )
            ],
        }

    return itinerary_node