from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from app.prompts import WEATHER_SYSTEM_PROMPT
from app.schemas import AgentTrace
from app.state import TravelState
from app.tools.weather import get_weather_forecast


def make_weather_node(llm: BaseChatModel):
    async def weather_node(state: TravelState) -> dict:
        req = state["req"]
        geo = state["geo"]
        forecast = await get_weather_forecast(geo["latitude"], geo["longitude"], req.days)

        resp = await llm.ainvoke(
            [
                SystemMessage(content=WEATHER_SYSTEM_PROMPT),
                HumanMessage(
                    content=f"Destination: {req.destination}, Days: {req.days}, Forecast: {forecast}"
                ),
            ]
        )
        text = str(resp.content)
        return {
            "weather_report": text,
            "traces": [
                AgentTrace(
                    agent="WeatherNode",
                    tools_used=["get_weather_forecast"],
                    summary=text[:180] + "...",
                )
            ],
        }

    return weather_node