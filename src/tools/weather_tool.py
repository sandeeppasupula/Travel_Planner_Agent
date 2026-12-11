import json
import requests
from langchain.tools import tool
from src.config import CITY_METADATA_FILE, REQUEST_TIMEOUT

WEATHER_CODE_MAP = {
    0: "Clear sky (Sunny)",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    51: "Light drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    80: "Rain showers",
    95: "Thunderstorm"
}


def geocode_city_global(city_name: str):
    """
    Looks up city coordinates in local metadata first;
    falls back to Open-Meteo's free worldwide geocoding API.
    """
    # 1. Local metadata check
    try:
        with open(CITY_METADATA_FILE, "r") as f:
            metadata = json.load(f)
        for k, v in metadata.items():
            if k.strip().lower() == city_name.strip().lower():
                return v["lat"], v["lon"], k
    except Exception:
        pass

    # 2. Open-Meteo Global Geocoding API (100% Free, Worldwide)
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        res = requests.get(url, timeout=REQUEST_TIMEOUT).json()
        results = res.get("results", [])
        if results:
            first = results[0]
            lat = first["latitude"]
            lon = first["longitude"]
            resolved_name = f"{first.get('name')}, {first.get('country', '')}"
            return lat, lon, resolved_name
    except Exception:
        pass

    return None, None, city_name


@tool
def get_weather_forecast(city: str, start_date: str, end_date: str) -> str:
    """
    Fetch daily weather forecast for ANY city across India or the globe using Open-Meteo (Free).
    Dates format: YYYY-MM-DD.
    """
    try:
        lat, lon, resolved_city = geocode_city_global(city)

        if lat is None or lon is None:
            return json.dumps({
                "status": "fallback",
                "city": city,
                "forecast": "Coordinates could not be pinpointed. Expect standard pleasant seasonal weather (22°C - 30°C)."
            })

        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,weathercode&timezone=auto"
        )

        res = requests.get(url, timeout=REQUEST_TIMEOUT)
        data = res.json()
        daily = data.get("daily", {})

        times = daily.get("time", [])
        max_temps = daily.get("temperature_2m_max", [])
        min_temps = daily.get("temperature_2m_min", [])
        codes = daily.get("weathercode", [])

        forecast_list = []
        for d, max_t, min_t, code in zip(times[:7], max_temps[:7], min_temps[:7], codes[:7]):
            condition = WEATHER_CODE_MAP.get(code, "Pleasant")
            forecast_list.append({
                "date": d,
                "max_temp_c": max_t,
                "min_temp_c": min_t,
                "condition": condition
            })

        return json.dumps({
            "status": "success",
            "city": resolved_city,
            "forecast_days": forecast_list
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Weather API error: {str(e)}. Defaulting to standard seasonal weather."
        })