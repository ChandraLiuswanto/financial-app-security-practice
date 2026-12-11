"""App-wide settings, such as how often prices refresh."""
from .. import db

LIMITS = {"refresh_minutes": (1, 60), "max_watchlist": (1, 50)}


def get_settings():
    return 200, {r["name"]: r["value"] for r in db.query_all("SELECT name, value FROM settings")}


def change_setting(user, name, value):
    """Return (status, body). Only known settings, within their limits."""
    if name not in LIMITS:
        return 400, {"message": "Unknown setting."}
    if not str(value).isdigit():
        return 400, {"message": "Use a whole number."}
    low, high = LIMITS[name]
    if not low <= int(value) <= high:
        return 400, {"message": f"Choose a number from {low} to {high}."}
    db.execute("UPDATE settings SET value = ? WHERE name = ?", (int(value), name))
    return 200, {"message": f"{name} is now {value}."}
