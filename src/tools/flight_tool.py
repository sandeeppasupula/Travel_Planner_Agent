import json
from typing import Optional
from langchain.tools import tool
from src.config import FLIGHTS_FILE


@tool
def search_flights(origin: str, destination: str, max_price: Optional[float] = None) -> str:
    """
    Search flights from origin to destination across local database or provide transit benchmarks.
    """
    try:
        with open(FLIGHTS_FILE, "r") as f:
            flights = json.load(f)

        orig_clean = origin.strip().lower()
        dest_clean = destination.strip().lower()

        direct = [
            flight for flight in flights
            if orig_clean in flight.get("from", "").strip().lower()
            and dest_clean in flight.get("to", "").strip().lower()
        ]

        if max_price:
            direct = [flight for flight in direct if flight.get("price", 0) <= max_price]

        if direct:
            direct.sort(key=lambda x: x.get("price", float("inf")))
            return json.dumps({
                "status": "success",
                "route_type": "direct",
                "flights_found": direct[:5]
            }, indent=2)

        # Fallback for any global or non-local Indian city
        return json.dumps({
            "status": "estimated_market_transit",
            "message": f"Direct chartered database flights between {origin} and {destination} require commercial routing.",
            "estimated_roundtrip_per_person": 5500.0,
            "recommended_carriers": ["IndiGo", "Air India", "Emirates", "Singapore Airlines", "Lufthansa"]
        }, indent=2)

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Flight tool error: {str(e)}"})