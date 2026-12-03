from typing import Annotated, Any
from typing_extensions import TypedDict
from app.schemas import AgentTrace, TripRequest


def merge_traces(left: list[AgentTrace], right: list[AgentTrace]) -> list[AgentTrace]:
    return left + right


class TravelState(TypedDict):
    req: TripRequest
    geo: dict[str, Any]
    weather_report: str
    culture_report: str
    budget_stays_report: str
    final_plan: str
    traces: Annotated[list[AgentTrace], merge_traces]