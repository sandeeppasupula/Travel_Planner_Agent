from typing import List, Optional, Any
from pydantic import BaseModel, Field

# Dataset Ingestion Schemas
class FlightRecord(BaseModel):
    flight_id: str
    airline: str
    from_city: str = Field(alias="from")
    to_city: str = Field(alias="to")
    departure_time: str
    arrival_time: str
    price: float

    class Config:
        populate_by_name = True


class HotelRecord(BaseModel):
    hotel_id: str
    name: str
    city: str
    stars: int = Field(ge=1, le=5)
    price_per_night: float
    amenities: List[str] = Field(default_factory=list)


class PlaceRecord(BaseModel):
    place_id: str
    name: str
    city: str
    type: str
    rating: float = Field(ge=0.0, le=5.0)
    entry_fee: float = 0.0
    ideal_time: str = "any"


class RestaurantRecord(BaseModel):
    restaurant_id: str
    name: str
    city: str
    cuisine: str
    avg_cost_for_two: float
    rating: float


class CityCoordinate(BaseModel):
    lat: float
    lon: float
    state: str
    airport_code: str


# Agent Structured Output Schemas
class ActivitySlot(BaseModel):
    time_of_day: str = Field(default="Morning", description="Morning, Afternoon, or Evening")
    place_name: str = Field(default="Local Sightseeing")
    category: str = Field(default="Sightseeing")
    entry_fee: float = Field(default=0.0)
    weather_reasoning: str = Field(default="Suitable for forecast conditions.")


class DayItinerary(BaseModel):
    day_number: int = Field(default=1)
    date: str = Field(default="Day 1")
    weather_forecast: str = Field(default="Pleasant")
    activities: List[ActivitySlot] = Field(default_factory=list)
    recommended_dining: str = Field(default="Local authentic cuisine")
    daily_food_cost_estimate: float = Field(default=800.0)


class BudgetBreakdown(BaseModel):
    flight_cost: float = Field(default=0.0)
    hotel_cost_per_night: float = Field(default=0.0)
    total_nights: int = Field(default=1)
    hotel_total_cost: float = Field(default=0.0)
    activities_total_entry_fees: float = Field(default=0.0)
    food_total_cost: float = Field(default=0.0)
    total_trip_cost: float = Field(default=0.0)
    user_budget_limit: float = Field(default=0.0)
    is_under_budget: bool = Field(default=True)


class CompleteTravelPlan(BaseModel):
    trip_title: str = Field(default="Personalized Travel Itinerary")
    origin: str = Field(default="")
    destination: str = Field(default="")
    travel_dates: str = Field(default="")
    selected_flight: str = Field(default="Selected carrier")
    selected_hotel: str = Field(default="Selected hotel")
    itinerary: List[DayItinerary] = Field(default_factory=list)
    budget: BudgetBreakdown = Field(default_factory=BudgetBreakdown)
    agent_justification: str = Field(default="")