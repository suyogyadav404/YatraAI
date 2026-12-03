from app.schemas import AgentTrace
from app.state import TravelState
from app.tools.geocoding import geocode_city


def make_scout_node():
    async def scout_node(state: TravelState) -> dict:
        req = state["req"]
        geo = await geocode_city(req.destination)
        if "error" in geo:
            raise ValueError(geo["error"])

        return {
            "geo": geo,
            "traces": [
                AgentTrace(
                    agent="ScoutNode",
                    tools_used=["geocode_city"],
                    summary=f"Resolved {geo.get('display_name', req.destination)}",
                )
            ],
        }

    return scout_node