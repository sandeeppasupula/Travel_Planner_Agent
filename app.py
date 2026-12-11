import json
from datetime import date, timedelta
import streamlit as st
from src.agent import generate_structured_itinerary

st.set_page_config(
    page_title="AI Agentic Travel Planner",
    page_icon="✈️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("✈️ Agentic AI Travel Optimization Engine")
st.caption("Autonomous multi-tool travel planning powered by LangChain, Groq, and Open-Meteo REST API (Worldwide)")
st.markdown("---")

today = date.today()

with st.sidebar:
    st.header("📍 Trip Parameters")

    col_orig, col_dest = st.columns(2)
    with col_orig:
        origin = st.text_input("Departure City", value="Hyderabad")
    with col_dest:
        destination = st.text_input("Destination City", value="Ladakh")

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        start_date = st.date_input(
            "Start Date",
            value=today + timedelta(days=5),
            min_value=today,
            max_value=today + timedelta(days=365)
        )
    with col_d2:
        end_date = st.date_input(
            "End Date",
            value=start_date + timedelta(days=6),
            min_value=start_date + timedelta(days=1),
            max_value=start_date + timedelta(days=30)
        )

    duration_days = (end_date - start_date).days
    st.info(f"⏱️ Trip Duration: **{duration_days} Day(s)** ({start_date.strftime('%d %b')} – {end_date.strftime('%d %b %Y')})")

    num_travelers = st.number_input("Number of Travelers", min_value=1, max_value=10, value=1)
    budget = st.number_input("Total Budget Ceiling (₹)", min_value=5000, max_value=500000, value=30000, step=1000)

    st.subheader("🎯 Travel Style & Preferences")
    interests = st.multiselect(
        "Interests / Vibe",
        ["Beaches", "Heritage & Forts", "Museums & Culture", "Local Markets & Shopping", "Culinary & Dining", "Lakes & Nature", "Nightlife"],
        default=["Heritage & Forts", "Culinary & Dining"]
    )

    custom_notes = st.text_input("Special Requests", "Include reputable local food spots")

    plan_button = st.button("Generate Optimized Itinerary", type="primary", use_container_width=True)

if plan_button:
    if not origin.strip() or not destination.strip():
        st.error("Please enter both departure and destination cities.")
    elif origin.strip().lower() == destination.strip().lower():
        st.error("Departure and destination cities cannot be identical.")
    else:
        user_prompt = (
            f"Plan a detailed {duration_days}-day trip from {origin.strip()} to {destination.strip()} for {num_travelers} traveler(s) "
            f"from {start_date} to {end_date}. "
            f"Total budget ceiling is ₹{budget}. "
            f"Interests: {', '.join(interests)}. Special Notes: {custom_notes}. "
            f"Ensure every single day from Day 1 to Day {duration_days} has distinct sights, stay recommendations, and local dining spots."
        )

        with st.status("🤖 Agent is analyzing routes, lodging, POIs, and weather...", expanded=True) as status:
            st.write(f"🔍 Step 1: Searching transit options ({origin} ➔ {destination})...")
            st.write(f"🏨 Step 2: Evaluating accommodations in {destination}...")
            st.write(f"🌤️ Step 3: Fetching live Open-Meteo forecasts for {destination}...")
            st.write(f"🏛️ Step 4: Structuring day-by-day POIs matched to weather slots...")
            st.write("💰 Step 5: Auditing expenses against budget ceiling...")

            try:
                result = generate_structured_itinerary(user_prompt)
                status.update(label="✅ Autonomous Plan Generated Successfully!", state="complete", expanded=False)
            except Exception as e:
                status.update(label="❌ Generation Failed", state="error", expanded=True)
                st.error(f"Error during agent execution: {str(e)}")
                st.stop()

        raw_md = result.get("markdown_summary", "")
        plan_data = result.get("structured_data", {})
        budget_info = plan_data.get("budget", {})

        # Top Metric Cards
        st.subheader("📊 Itinerary & Budget Overview")
        m1, m2, m3, m4 = st.columns(4)

        total_cost = budget_info.get("total_trip_cost", 0.0)
        budget_limit = budget_info.get("user_budget_limit", float(budget))
        under_budget = budget_info.get("is_under_budget", True)

        m1.metric(
            "Total Trip Cost",
            f"₹{total_cost:,.2f}",
            delta=f"{'Under Budget' if under_budget else 'Over Budget'}",
            delta_color="normal" if under_budget else "inverse"
        )
        m2.metric("Budget Ceiling", f"₹{budget_limit:,.2f}")
        m3.metric("Selected Flight", plan_data.get("selected_flight", "Direct Route")[:22])
        m4.metric("Lodging", plan_data.get("selected_hotel", f"Hotel in {destination}")[:22])

        st.markdown("---")

        # Stay & Transport Card Summary
        st.subheader("🏨 Lodging & Transit Recommendations")
        c_stay, c_flight = st.columns(2)
        with c_stay:
            st.info(f"**Recommended Lodging:** {plan_data.get('selected_hotel')}\n\n*Estimated Rate:* ₹{budget_info.get('hotel_cost_per_night', 2600.0):,.0f} / night")
        with c_flight:
            st.info(f"**Recommended Transit:** {plan_data.get('selected_flight')}\n\n*Estimated Fare:* ₹{budget_info.get('flight_cost', 5400.0):,.0f}")

        st.markdown("---")

        # Day-by-Day Itinerary Flow
        st.subheader(f"🗓️ {duration_days}-Day Itinerary for {destination}")
        st.write(f"**Travel Period:** {start_date.strftime('%d %b %Y')} to {end_date.strftime('%d %b %Y')}")

        days = plan_data.get("itinerary", [])
        if days:
            tab_names = [f"Day {d.get('day_number', idx+1)}" for idx, d in enumerate(days)]
            tabs = st.tabs(tab_names)

            for idx, tab in enumerate(tabs):
                day_item = days[idx]
                with tab:
                    st.markdown(f"#### 📅 Schedule for Day {day_item.get('day_number', idx+1)}")
                    st.caption(f"Forecast: {day_item.get('weather_forecast', 'Pleasant and suitable for touring')}")

                    activities = day_item.get("activities", [])
                    if activities:
                        st.markdown("##### 📍 Sights & Highlights")
                        for act in activities:
                            st.markdown(
                                f"- **{act.get('time_of_day', 'Slot')}:** {act.get('place_name', 'Sightseeing')} "
                                f"— *Estimated Fee: ₹{act.get('entry_fee', 50.0):,.0f}*\n"
                                f"  *Reasoning:* {act.get('weather_reasoning', 'Fits slot condition.')}"
                            )

                    st.markdown("##### 🍽️ Recommended Dining")
                    st.write(f"**Spot:** {day_item.get('recommended_dining', f'Top local restaurant in {destination}')}")
                    st.write(f"**Estimated Daily Food Cost:** ₹{day_item.get('daily_food_cost_estimate', 850.0):,.2f}")

                    if day_item.get("full_notes"):
                        with st.expander("📖 View Full Day Details"):
                            st.markdown(day_item.get("full_notes"))
        else:
            # If no tabs parsed, render the full synthesized markdown directly
            st.markdown(raw_md)

        st.markdown("---")

        # Financial Audit & Export
        col_audit, col_export = st.columns(2)
        with col_audit:
            st.subheader("💵 Financial Audit")
            st.write(f"• **Flight Total:** ₹{budget_info.get('flight_cost', 0.0):,.2f}")
            st.write(f"• **Hotel ({budget_info.get('total_nights', max(duration_days-1, 1))} nights):** ₹{budget_info.get('hotel_total_cost', 0.0):,.2f}")
            st.write(f"• **Sightseeing & Entry Fees:** ₹{budget_info.get('activities_total_entry_fees', 0.0):,.2f}")
            st.write(f"• **Food & Dining Estimate:** ₹{budget_info.get('food_total_cost', 0.0):,.2f}")
            st.markdown(f"### **Total: ₹{total_cost:,.2f}**")

        with col_export:
            st.subheader("📥 Export Itinerary")
            json_export = json.dumps(plan_data, indent=2)
            st.download_button(
                label="Download Itinerary (JSON)",
                data=json_export,
                file_name=f"trip_plan_{origin}_to_{destination}.json",
                mime="application/json",
                use_container_width=True
            )

        with st.expander("📝 View Full Synthesized Agent Scratchpad (All Notes & Packing)"):
            st.markdown(raw_md)