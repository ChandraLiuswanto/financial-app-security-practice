"""Each user's own watchlist."""
from .. import db


def get_watchlist(user):
    rows = db.query_all(
        "SELECT w.id, p.symbol, p.name, p.price FROM watchlist w "
        "JOIN prices p ON p.symbol = w.symbol WHERE w.user_id = ? ORDER BY p.symbol",
        (user["id"],),
    )
    return 200, {"items": rows}


def add_symbol(user, symbol):
    symbol = (symbol or "").strip().upper()
    if not db.query_one("SELECT 1 FROM prices WHERE symbol = ?", (symbol,)):
        return 404, {"message": "Unknown symbol."}
    limit = db.query_one("SELECT value FROM settings WHERE name = 'max_watchlist'")["value"]
    count = db.query_one("SELECT COUNT(*) AS n FROM watchlist WHERE user_id = ?", (user["id"],))["n"]
    if count >= limit:
        return 400, {"message": f"Your watchlist is full ({limit} symbols)."}
    db.execute("INSERT OR IGNORE INTO watchlist (user_id, symbol) VALUES (?, ?)", (user["id"], symbol))
    return 201, {"message": f"{symbol} added."}


def remove_item(user, item_id):
    """Remove one watchlist row by id."""
    removed = db.execute("DELETE FROM watchlist WHERE id = ?", (item_id,))
    if not removed:
        return 404, {"message": "Not on the watchlist."}
    return 200, {"message": "Removed."}
