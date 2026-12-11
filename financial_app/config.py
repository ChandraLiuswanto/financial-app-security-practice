"""Settings for the practice Financial App."""
import os

API_KEY = "FAKE-KEY-123"  # price service key
PRICE_SOURCE = os.environ.get("PRICE_SOURCE", "http://10.20.0.7:8080/internal/prices")

HOST = "127.0.0.1"  # this computer only
PORT = int(os.environ.get("APP_PORT", "8000"))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.environ.get("APP_DB", os.path.join(ROOT, "data", "app.db"))
SEED_PATH = os.path.join(ROOT, "data", "seed.json")
