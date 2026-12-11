import json
from src.config import (
    FLIGHTS_FILE,
    HOTELS_FILE,
    PLACES_FILE,
    RESTAURANTS_FILE,
    CITY_METADATA_FILE,
    GROQ_API_KEY
)
from src.schemas import (
    FlightRecord,
    HotelRecord,
    PlaceRecord,
    RestaurantRecord,
    CityCoordinate
)

def test_phase1():
    print("--- [1/5] Checking API Key ---")
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        print("[!] Note: GROQ_API_KEY is placeholder. (You can add real key from console.groq.com before Phase 3)")
    else:
        print("[OK] GROQ_API_KEY is set.")

    print("\n--- [2/5] Validating Flights Dataset ---")
    with open(FLIGHTS_FILE, "r") as f:
        flights = [FlightRecord(**x) for x in json.load(f)]
    print(f"[OK] {len(flights)} Flights loaded and validated.")

    print("\n--- [3/5] Validating Hotels Dataset ---")
    with open(HOTELS_FILE, "r") as f:
        hotels = [HotelRecord(**x) for x in json.load(f)]
    print(f"[OK] {len(hotels)} Hotels loaded and validated.")

    print("\n--- [4/5] Validating Places & Restaurants ---")
    with open(PLACES_FILE, "r") as f:
        places = [PlaceRecord(**x) for x in json.load(f)]
    print(f"[OK] {len(places)} Attractions loaded and validated.")

    with open(RESTAURANTS_FILE, "r") as f:
        restaurants = [RestaurantRecord(**x) for x in json.load(f)]
    print(f"[OK] {len(restaurants)} Restaurants loaded and validated.")

    print("\n--- [5/5] Validating City Coordinates ---")
    with open(CITY_METADATA_FILE, "r") as f:
        coords = json.load(f)
    for c, d in coords.items():
        CityCoordinate(**d)
    print(f"[OK] Verified coordinates for: {', '.join(coords.keys())}")

    print("\n==========================================")
    print("   PHASE 1 ALL CHECKS PASSED SUCCESSFULLY ")
    print("==========================================")

if __name__ == "__main__":
    test_phase1()