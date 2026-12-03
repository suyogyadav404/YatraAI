from pydantic import BaseModel, Field


class TripRequest(BaseModel):
    origin_city: str = Field(default="Pune", min_length=2, max_length=80)
    destination: str = Field(..., min_length=2, max_length=100)
    days: int = Field(default=4, ge=1, le=14)
    budget_inr: int = Field(default=15000, ge=1000, le=5000000)
    travel_style: str = Field(default="Solo / Backpacker")
    food_pref: str = Field(default="Vegetarian")
    interests: str = Field(default="Sightseeing, local street food, culture, scenic spots")


class AgentTrace(BaseModel):
    agent: str
    tools_used: list[str]
    summary: str


class TripResponse(BaseModel):
    plan: str
    agents_trace: list[AgentTrace]