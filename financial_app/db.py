"""Small SQLite helpers. The database file is created on first run."""
import json
import math
import sqlite3
from datetime import date, timedelta

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, username TEXT UNIQUE, role TEXT, password_hash TEXT, salt TEXT);
CREATE TABLE IF NOT EXISTS prices (symbol TEXT PRIMARY KEY, name TEXT, price INTEGER, updated TEXT);
CREATE TABLE IF NOT EXISTS history (symbol TEXT, day TEXT, price INTEGER, PRIMARY KEY (symbol, day));
CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY, user_id INTEGER, symbol TEXT, UNIQUE (user_id, symbol));
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value INTEGER);
"""


def connect():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def query_all(sql, params=()):
    with connect() as conn:
        return [dict(r) for r in conn.execute(sql, params)]


def query_one(sql, params=()):
    rows = query_all(sql, params)
    return rows[0] if rows else None


def execute(sql, params=()):
    with connect() as conn:
        return conn.execute(sql, params).rowcount


def init_db():
    """Create tables and load sample data if the database is empty."""
    from .auth import hash_password  # avoid a circular import

    with connect() as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
            return
        seed = json.load(open(config.SEED_PATH, encoding="utf-8"))
        for u in seed["users"]:
            pw_hash, salt = hash_password(seed["practice_password"])
            conn.execute(
                "INSERT INTO users (username, role, password_hash, salt) VALUES (?, ?, ?, ?)",
                (u["username"], u["role"], pw_hash, salt),
            )
        start = date.fromisoformat(seed["history_start"])
        for p in seed["prices"]:
            conn.execute("INSERT INTO prices VALUES (?, ?, ?, ?)",
                         (p["symbol"], p["name"], p["price"], seed["updated"]))
            days = seed["history_days"]
            for i in range(days):
                day = (start + timedelta(days=i)).isoformat()
                # Made-up wavy history that ends on today's sample price.
                back = days - 1 - i
                wave = math.sin(i / 2.3 + len(p["symbol"]) + ord(p["symbol"][0])) * 0.025
                drift = back * p["drift"]
                price = p["price"] if back == 0 else round(p["price"] * (1 + wave - drift) / 10) * 10
                conn.execute("INSERT INTO history VALUES (?, ?, ?)", (p["symbol"], day, price))
        for name, value in seed["settings"].items():
            conn.execute("INSERT INTO settings VALUES (?, ?)", (name, value))
