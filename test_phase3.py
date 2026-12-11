from src.agent import generate_structured_itinerary


def test_phase3():
    print("==========================================")
    print("   STARTING PHASE 3 AGENTIC REASONING TEST ")
    print("==========================================")

    test_query = (
        "Plan a 3-day trip from Delhi to Goa for 2 travelers from 2026-11-12 to 2026-11-14. "
        "Our total budget is ₹25,000. We prefer beaches and heritage sights."
    )

    print(f"\nUser Query: {test_query}\n")
    print("--- Running Agent Reasoning Loop ---")

    output = generate_structured_itinerary(test_query)

    print("\n--- [OK] Agent Raw Synthesized Summary ---")
    print(output["markdown_summary"][:500] + "...\n")

    print("--- [OK] Validating Pydantic Schema Output ---")
    data = output["structured_data"]
    assert "itinerary" in data and len(data["itinerary"]) > 0, "Itinerary parsing failed!"
    assert "budget" in data, "Budget missing in structured output!"

    print(f"Trip Title: {data.get('trip_title')}")
    print(f"Selected Flight: {data.get('selected_flight')}")
    print(f"Selected Hotel: {data.get('selected_hotel')}")
    print(f"Calculated Total Cost: ₹{data['budget'].get('total_trip_cost')}")
    print(f"Under Budget: {data['budget'].get('is_under_budget')}")

    print("\n==========================================")
    print("   PHASE 3 ALL CHECKS PASSED SUCCESSFULLY ")
    print("==========================================")


if __name__ == "__main__":
    test_phase3()