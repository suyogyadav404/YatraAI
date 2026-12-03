import asyncio
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from app.prompts import CULTURE_SYSTEM_PROMPT
from app.schemas import AgentTrace
from app.state import TravelState
from app.tools.attractions import find_nearby_landmarks
from app.tools.country import get_country_info


def make_culture_node(llm: BaseChatModel):
    async def culture_node(state: TravelState) -> dict:
        req = state["req"]
        geo = state["geo"]
        country = geo.get("country") or req.destination

        landmarks, country_info = await asyncio.gather(
            find_nearby_landmarks(geo["latitude"], geo["longitude"], limit=10),
            get_country_info(country),
        )

        resp = await llm.ainvoke(
            [
                SystemMessage(content=CULTURE_SYSTEM_PROMPT),
                HumanMessage(
                    content=(
                        f"Destination: {req.destination}, Country: {country}, "
                        f"Interests: {req.interests}\nLandmarks: {landmarks}\nCountry: {country_info}"
                    )
                ),
            ]
        )
        text = str(resp.content)
        return {
            "culture_report": text,
            "traces": [
                AgentTrace(
                    agent="CultureNode",
                    tools_used=["find_nearby_landmarks", "get_country_info"],
                    summary=text[:180] + "...",
                )
            ],
        }

    return culture_node