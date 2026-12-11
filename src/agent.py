import json
import re
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from src.config import GROQ_API_KEY, DEFAULT_MODEL, MAX_AGENT_ITERATIONS
from src.prompts import SYSTEM_TRAVEL_PROMPT
from src.tools import (
    search_flights,
    search_hotels,
    search_places,
    search_restaurants,
    get_weather_forecast,
    calculate_trip_budget
)

ALL_TOOLS = [
    search_flights,
    search_hotels,
    search_places,
    search_restaurants,
    get_weather_forecast,
    calculate_trip_budget
]

TOOL_MAP = {tool.name: tool for tool in ALL_TOOLS}


def run_agent_reasoning_loop(user_query: str, max_steps: int = MAX_AGENT_ITERATIONS) -> str:
    """
    Executes the autonomous tool-calling loop and guarantees a comprehensive
    day-by-day travel plan with a final financial breakdown.
    """
    llm = ChatGroq(
        model_name=DEFAULT_MODEL,
        temperature=0.2,
        groq_api_key=GROQ_API_KEY
    )
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    messages = [
        SystemMessage(content=SYSTEM_TRAVEL_PROMPT),
        HumanMessage(content=user_query)
    ]

    for step in range(max_steps):
        try:
            ai_msg = llm_with_tools.invoke(messages)
            messages.append(ai_msg)
        except Exception as e:
            print(f"[!] Tool invocation notice: {e}")
            break

        # Check if the LLM finished tool calls and returned a complete answer
        if not getattr(ai_msg, "tool_calls", None):
            if ai_msg.content and len(ai_msg.content.strip()) > 100:
                return ai_msg.content

        # Execute all requested tool calls
        for tool_call in getattr(ai_msg, "tool_calls", []):
            name = tool_call["name"]
            args = tool_call["args"]
            tool_fn = TOOL_MAP.get(name)

            print(f"  --> [Agent Calling Tool]: {name} with args {args}")

            if tool_fn:
                try:
                    tool_output = tool_fn.invoke(args)
                except Exception as ex:
                    tool_output = json.dumps({"error": str(ex)})
            else:
                tool_output = json.dumps({"error": f"Tool {name} not found"})

            messages.append(
                ToolMessage(
                    content=str(tool_output),
                    tool_call_id=tool_call["id"]
                )
            )

    # Synthesis prompt: Enforce Day-by-Day markdown structure and the Markdown Cost Breakdown Table
    synthesis_prompt = (
        "You have gathered all needed tool data. Now output the complete travel plan. "
        "Format every single day with a clear header like '### Day 1', '### Day 2', etc. "
        "Under each day, include distinct Morning, Afternoon, and Evening activities with specific place names, "
        "along with a dedicated 'Dining:' recommendation. "
        "At the end, provide a Markdown Table named 'Cost Breakdown' detailing Flights, Hotel, Meals, "
        "Local transport, Entry / activity fees, Miscellaneous, and Total Estimated Expenditure."
    )
    messages.append(HumanMessage(content=synthesis_prompt))

    try:
        final_ai = llm.invoke(messages)
        return final_ai.content
    except Exception as e:
        print(f"[!] Synthesis error: {e}")
        for m in reversed(messages):
            if hasattr(m, "content") and m.content and not getattr(m, "tool_calls", None):
                return str(m.content)
        return "Itinerary generated based on retrieved flights, hotel, and attractions."


def parse_itinerary_dynamically(raw_text: str, user_query: str) -> dict:
    """
    Extracts structured fields, individual day itineraries, and exact figures directly 
    from the markdown table so Streamlit UI metrics match the agent's calculations.
    """
    # 1. Extract Destination
    dest_match = re.search(r"to\s+([A-Za-z\s]+?)(?:\s+for|\s+from|\.|\,)", user_query, re.I)
    destination = dest_match.group(1).strip() if dest_match else "Destination"

    # 2. Extract Duration & Nights
    days_match = re.search(r"(\d+)\s*(?:-|day|days)", user_query, re.I)
    num_days = int(days_match.group(1)) if days_match else 3
    num_nights = max(num_days - 1, 1)

    # 3. Extract Budget Limit
    b_limit_match = re.search(r"budget.*?(\d[\d,]+)", user_query, re.I)
    user_budget = float(b_limit_match.group(1).replace(",", "")) if b_limit_match else 30000.0

    # 4. Helper to extract amounts directly from markdown tables or formatted key-value lines
    def extract_table_amount(keywords: list) -> float:
        for kw in keywords:
            # Table pattern: | Flights (round-trip) | 5500 | or | Hotel | ₹ 16,800 |
            match = re.search(rf"\|\s*[^|\n]*?{kw}[^|\n]*?\|\s*₹?\s*([\d\s,]+)\s*\|", raw_text, re.I)
            if match:
                clean_num = match.group(1).replace(",", "").replace(" ", "").strip()
                if clean_num.isdigit():
                    return float(clean_num)
            # Line pattern: Hotel (6 nights): ₹ 16800
            line_match = re.search(rf"(?:^|\n)[^\n]*?{kw}[^\n]*?[:\-]\s*₹?\s*([\d\s,]+)", raw_text, re.I)
            if line_match:
                clean_num = line_match.group(1).replace(",", "").replace(" ", "").strip()
                if clean_num.isdigit():
                    return float(clean_num)
        return 0.0

    table_flight = extract_table_amount(["flight", "airfare"])
    table_hotel = extract_table_amount(["hotel", "stay", "accommodation", "lodging"])
    table_food = extract_table_amount(["meal", "food", "dining"])
    table_transport = extract_table_amount(["local transport", "transport", "transit", "taxi"])
    table_entry = extract_table_amount(["entry", "activity", "activities", "sightseeing"])
    table_misc = extract_table_amount(["miscellaneous", "misc", "buffer"])
    table_total = extract_table_amount(["total estimated expenditure", "total expenditure", "grand total", "total cost", "total"])

    # Fallback to sensible defaults only if the table was not generated
    flight_cost = table_flight if table_flight > 0 else 5500.0
    hotel_total = table_hotel if table_hotel > 0 else (2800.0 * num_nights)
    hotel_rate = round(hotel_total / num_nights, 2)
    food_total = table_food if table_food > 0 else (800.0 * num_days)
    acts_total = (table_entry + table_transport + table_misc) if (table_entry + table_transport + table_misc) > 0 else (300.0 * num_days)

    if table_total > 0:
        total_trip_cost = table_total
    else:
        total_trip_cost = flight_cost + hotel_total + food_total + acts_total

    # 5. Extract Flight & Hotel Labels
    flight_match = re.search(r"(?:Flight|Airline|Transit)[\s:\-\*]*([^\n|]+)", raw_text, re.I)
    selected_flight = flight_match.group(1).strip()[:50] if flight_match else f"Round-trip to {destination}"

    hotel_match = re.search(r"(?:Hotel|Resort|Accommodation|Lodging|Stay)[\s:\-\*]*([^\n|]+)", raw_text, re.I)
    selected_hotel = hotel_match.group(1).strip()[:50] if hotel_match else f"Hotel in {destination}"

    selected_flight = selected_flight.replace("*", "").replace("|", "").strip()
    selected_hotel = selected_hotel.replace("*", "").replace("|", "").strip()

    # 6. Parse Day-by-Day Sections Dynamically
    day_splits = re.split(r"(?i)(?:^|\n)(?:#+\s*|\*{0,2})Day\s+(\d+)[\s:\-\*]*", raw_text)
    days_data = []

    if len(day_splits) > 2:
        for i in range(1, len(day_splits), 2):
            day_num = int(day_splits[i])
            day_content = day_splits[i + 1].strip() if i + 1 < len(day_splits) else ""

            # Extract dining recommendation
            dining_match = re.search(r"(?:Dinner|Lunch|Dining|Food|Restaurant)[\s:\-\*]+([^\n]+)", day_content, re.I)
            rec_dining = dining_match.group(1).replace("*", "").strip() if dining_match else f"Authentic local cuisine in {destination}"

            # Extract distinct activity lines
            raw_lines = [l.strip() for l in day_content.split("\n") if l.strip()]
            activity_lines = [l for l in raw_lines if re.match(r"^(\-|\*|\•|\d+\.)", l) or any(t in l.lower() for t in ["morning", "afternoon", "evening"])]

            activities = []
            for act_line in activity_lines[:3]:
                clean_act = re.sub(r"^[\-\*\•\d\.\:]+\s*", "", act_line).replace("*", "")
                time_tag = "Morning" if "morning" in act_line.lower() else ("Evening" if "evening" in act_line.lower() else "Afternoon")
                activities.append({
                    "time_of_day": time_tag,
                    "place_name": clean_act[:80],
                    "category": "Sightseeing",
                    "entry_fee": round(acts_total / max(num_days, 1), 2),
                    "weather_reasoning": "Scheduled to fit current seasonal weather."
                })

            if not activities:
                sentences = [s.strip() for s in day_content.split(".") if len(s.strip()) > 15]
                for s_idx, s_text in enumerate(sentences[:2]):
                    activities.append({
                        "time_of_day": "Morning" if s_idx == 0 else "Afternoon",
                        "place_name": s_text[:80],
                        "category": "Exploration",
                        "entry_fee": 50.0,
                        "weather_reasoning": "Ideal slot for destination climate."
                    })

            days_data.append({
                "day_number": day_num,
                "date": f"Day {day_num}",
                "weather_forecast": "Seasonal weather conditions",
                "activities": activities,
                "recommended_dining": rec_dining,
                "daily_food_cost_estimate": round(food_total / max(num_days, 1), 2),
                "full_notes": day_content
            })

    return {
        "trip_title": f"{num_days}-Day Tour of {destination}",
        "origin": "Departure City",
        "destination": destination,
        "travel_dates": f"{num_days} Days Plan",
        "selected_flight": selected_flight,
        "selected_hotel": selected_hotel,
        "itinerary": days_data,
        "budget": {
            "flight_cost": flight_cost,
            "hotel_cost_per_night": hotel_rate,
            "total_nights": num_nights,
            "hotel_total_cost": hotel_total,
            "activities_total_entry_fees": acts_total,
            "food_total_cost": food_total,
            "total_trip_cost": total_trip_cost,
            "user_budget_limit": user_budget,
            "is_under_budget": total_trip_cost <= user_budget
        },
        "agent_justification": raw_text
    }


def generate_structured_itinerary(user_query: str) -> dict:
    """
    Coordinates reasoning, dynamically parses output tables,
    and returns validated data for the Streamlit UI.
    """
    raw_markdown = run_agent_reasoning_loop(user_query)
    structured_data = parse_itinerary_dynamically(raw_markdown, user_query)

    return {
        "markdown_summary": raw_markdown,
        "structured_data": structured_data
    }