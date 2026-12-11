import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

FLIGHTS_FILE = DATA_DIR / "flights.json"
HOTELS_FILE = DATA_DIR / "hotels.json"
PLACES_FILE = DATA_DIR / "places.json"
RESTAURANTS_FILE = DATA_DIR / "restaurants.json"
CITY_METADATA_FILE = DATA_DIR / "city_metadata.json"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Exact active model from your Groq API response
DEFAULT_MODEL = "openai/gpt-oss-120b"

MAX_AGENT_ITERATIONS = 8
REQUEST_TIMEOUT = 10