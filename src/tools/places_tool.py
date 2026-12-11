import json
from typing import Optional
from langchain.tools import tool
from src.config import PLACES_FILE


@tool
def search_places(
    city: str,
    place_type: Optional[str] = None,
    category: Optional[str] = None,
    preferred_time: Optional[str] = None,
    max_results: Optional[int] = 8
) -> str:
    """
    Search tourist spots, monuments, and attractions in a city.
    Filter by place_type or category (beach, fort, museum, temple, lake, market, monument, heritage).
    Filter by preferred_time (morning, afternoon, evening, any).
    """
    try:
        with open(PLACES_FILE, "r") as f:
            places = json.load(f)

        city_clean = city.strip().lower()
        matched = [p for p in places if p.get("city", "").strip().lower() == city_clean]

        filter_category = place_type or category
        if filter_category:
            cat_clean = filter_category.strip().lower()
            matched = [
                p for p in matched
                if cat_clean in p.get("type", "").lower()
                or (cat_clean == "heritage" and p.get("type", "").lower() in ["fort", "monument", "temple", "museum"])
            ]

        if preferred_time and preferred_time.lower() != "any":
            time_clean = preferred_time.strip().lower()
            matched = [
                p for p in matched
                if p.get("ideal_time", "").lower() in [time_clean, "any"]
            ]

        matched.sort(key=lambda x: x.get("rating", 0), reverse=True)

        if not matched:
            fallback = [p for p in places if p.get("city", "").strip().lower() == city_clean]
            fallback.sort(key=lambda x: x.get("rating", 0), reverse=True)
            return json.dumps({
                "status": "partial_match",
                "message": f"No direct match for '{filter_category}' in {city}. Showing top attractions:",
                "places": fallback[:max_results]
            }, indent=2)

        return json.dumps({
            "status": "success",
            "total_found": len(matched),
            "places": matched[:max_results]
        }, indent=2)

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Places tool error: {str(e)}"})