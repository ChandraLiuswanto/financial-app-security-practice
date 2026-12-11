"""Price report between two dates, from sample history."""
from datetime import date

from .. import db


def price_report(symbol, start, end):
    """Return (status, body) with one row per day from start to end."""
    symbol = (symbol or "").strip().upper()
    try:
        first = date.fromisoformat(start or "")
        last = date.fromisoformat(end or "")
    except ValueError:
        return 400, {"message": "Use dates like 2026-06-10."}
    rows = db.query_all(
        "SELECT day, price FROM history WHERE symbol = ? AND day BETWEEN ? AND ? ORDER BY day",
        (symbol, first.isoformat(), last.isoformat()),
    )
    return 200, {"symbol": symbol, "start": start, "end": end, "days": len(rows), "rows": rows}
