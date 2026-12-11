import json
from src.tools import (
    search_flights,
    search_hotels,
    search_places,
    search_restaurants,
    get_weather_forecast,
    calculate_trip_budget
)

def test_phase2():
    print("=== [1/6] Testing Flight Search Tool ===")
    res_flight = search_flights.invoke({"origin": "Delhi", "destination": "Goa"})
    data = json.loads(res_flight)
    assert data["status"] == "success", "Flight search failed!"
    print(f"[OK] Found direct flight: {data['flights_found'][0]['airline']} @ ₹{data['flights_found'][0]['price']}")

    print("\n=== [2/6] Testing Hotel Search Tool ===")
    res_hotel = search_hotels.invoke({"city": "Goa", "min_stars": 4})
    data_hotel = json.loads(res_hotel)
    assert data_hotel["status"] == "success", "Hotel search failed!"
    print(f"[OK] Found hotel: {data_hotel['hotels'][0]['name']} (Stars: {data_hotel['hotels'][0]['stars']})")

    print("\n=== [3/6] Testing Places Search Tool ===")
    res_places = search_places.invoke({"city": "Goa", "place_type": "beach"})
    data_places = json.loads(res_places)
    assert data_places["status"] == "success", "Places search failed!"
    print(f"[OK] Found attraction: {data_places['places'][0]['name']}")

    print("\n=== [4/6] Testing Dining Search Tool ===")
    res_dining = search_restaurants.invoke({"city": "Goa"})
    data_dining = json.loads(res_dining)
    assert data_dining["status"] == "success", "Dining search failed!"
    print(f"[OK] Found restaurant: {data_dining['restaurants'][0]['name']}")

    print("\n=== [5/6] Testing Live Open-Meteo Weather Tool (REST API) ===")
    res_weather = get_weather_forecast.invoke({"city": "Goa", "start_date": "2026-11-10", "end_date": "2026-11-12"})
    data_weather = json.loads(res_weather)
    assert data_weather["status"] == "success", "Weather API call failed!"
    day1 = data_weather["forecast_days"][0]
    print(f"[OK] Live forecast for {data_weather['city']}: {day1['date']} -> {day1['condition']}, High {day1['max_temp_c']}°C")

    print("\n=== [6/6] Testing Budget Calculator Tool ===")
    res_budget = calculate_trip_budget.invoke({
        "flight_cost": 4800.0,
        "hotel_nightly_rate": 3200.0,
        "num_nights": 2,
        "total_entry_fees": 100.0,
        "daily_food_allowance": 800.0,
        "user_budget_limit": 15000.0
    })
    data_budget = json.loads(res_budget)
    assert data_budget["is_under_budget"] is True, "Budget logic failed!"
    print(f"[OK] Grand Total: ₹{data_budget['grand_total']} (Status: {data_budget['margin']})")

    print("\n==========================================")
    print("   PHASE 2 ALL CHECKS PASSED SUCCESSFULLY ")
    print("==========================================")

if __name__ == "__main__":
    test_phase2()