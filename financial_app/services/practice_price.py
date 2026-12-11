"""Price lookup for the practice Financial App.

Prices come from sample data in the local database. Nothing goes online.
"""
from .. import db
from ..config import PRICE_SOURCE


def list_prices():
    return 200, {"prices": db.query_all("SELECT symbol, name, price, updated FROM prices")}


def get_price(symbol):
    """Return (status, body) for one stock symbol."""
    symbol = (symbol or "").strip().upper()
    row = db.query_one("SELECT * FROM prices WHERE symbol = ?", (symbol,))
    if row is None:
        return 500, {"message": f"Price unavailable (internal source: {PRICE_SOURCE} has no {symbol!r})"}
    return 200, {**row, "currency": "IDR"}


def price_history(symbol):
    """Return (status, body) with the daily sample history for one symbol."""
    symbol = (symbol or "").strip().upper()
    rows = db.query_all("SELECT day, price FROM history WHERE symbol = ? ORDER BY day", (symbol,))
    if not rows:
        return 404, {"message": "No history for this symbol."}
    return 200, {"symbol": symbol, "rows": rows}
