import json
from langchain.tools import tool


@tool
def calculate_trip_budget(
    flight_cost: float,
    hotel_nightly_rate: float,
    num_nights: int,
    total_entry_fees: float = 0.0,
    daily_food_allowance: float = 800.0,
    user_budget_limit: float = 20000.0
) -> str:
    """
    Deterministically calculate total travel expenses and evaluate against user budget.
    """
    try:
        hotel_total = hotel_nightly_rate * num_nights
        days = max(num_nights, 1)
        food_total = daily_food_allowance * days
        grand_total = flight_cost + hotel_total + total_entry_fees + food_total

        is_under_budget = grand_total <= user_budget_limit
        difference = abs(user_budget_limit - grand_total)

        summary = {
            "flight_cost": round(flight_cost, 2),
            "hotel_nightly_rate": round(hotel_nightly_rate, 2),
            "num_nights": num_nights,
            "hotel_total": round(hotel_total, 2),
            "total_entry_fees": round(total_entry_fees, 2),
            "food_total": round(food_total, 2),
            "grand_total": round(grand_total, 2),
            "user_budget_limit": round(user_budget_limit, 2),
            "is_under_budget": is_under_budget,
            "margin": f"₹{round(difference, 2)} {'remaining' if is_under_budget else 'over budget'}"
        }

        return json.dumps(summary, indent=2)

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Budget calculation error: {str(e)}"})