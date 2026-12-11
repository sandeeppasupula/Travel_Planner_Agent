import json
from typing import Optional
from langchain.tools import tool
from src.config import RESTAURANTS_FILE


@tool
def search_restaurants(city: str, max_cost_for_two: Optional[float] = None) -> str:
    """
    Search top-rated local restaurants and dining spots in a city to estimate food budgets.
    """
    try:
        with open(RESTAURANTS_FILE, "r") as f:
            restaurants = json.load(f)

        city_clean = city.strip().lower()
        matched = [r for r in restaurants if r.get("city", "").strip().lower() == city_clean]

        if max_cost_for_two:
            matched = [r for r in matched if r.get("avg_cost_for_two", 0) <= max_cost_for_two]

        matched.sort(key=lambda x: x.get("rating", 0), reverse=True)

        if not matched:
            return json.dumps({
                "status": "fallback",
                "message": f"Default dining estimate for {city}: ~INR 800 per person per day.",
                "suggested_allowance_per_day": 800.0
            }, indent=2)

        return json.dumps({
            "status": "success",
            "restaurants": matched[:3]
        }, indent=2)

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Dining tool error: {str(e)}"})