from langgraph.graph import END, START, StateGraph
from app.config import make_llm
from app.nodes.budget_stays import make_budget_stays_node
from app.nodes.culture import make_culture_node
from app.nodes.itinerary import make_itinerary_node
from app.nodes.scout import make_scout_node
from app.nodes.weather import make_weather_node
from app.schemas import TripRequest, TripResponse
from app.state import TravelState


def build_travel_graph():
    specialist_llm = make_llm(temperature=0.25)
    architect_llm = make_llm(temperature=0.4)

    builder = StateGraph(TravelState)
    builder.add_node("scout", make_scout_node())
    builder.add_node("weather", make_weather_node(specialist_llm))
    builder.add_node("culture", make_culture_node(specialist_llm))
    builder.add_node("budget_stays", make_budget_stays_node(specialist_llm))
    builder.add_node("itinerary", make_itinerary_node(architect_llm))

    builder.add_edge(START, "scout")
    builder.add_edge("scout", "weather")
    builder.add_edge("scout", "culture")
    builder.add_edge("scout", "budget_stays")

    builder.add_edge("weather", "itinerary")
    builder.add_edge("culture", "itinerary")
    builder.add_edge("budget_stays", "itinerary")
    builder.add_edge("itinerary", END)

    return builder.compile()


async def run_langgraph_trip(req: TripRequest) -> TripResponse:
    graph = build_travel_graph()
    result = await graph.ainvoke(
        {
            "req": req,
            "geo": {},
            "weather_report": "",
            "culture_report": "",
            "budget_stays_report": "",
            "final_plan": "",
            "traces": [],
        }
    )
    return TripResponse(plan=result["final_plan"], agents_trace=result["traces"])