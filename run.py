"""Start the practice Financial App: python3 run.py"""
import os
from pathlib import Path

# Load server settings from .env before the app reads its config.
env = Path(__file__).with_name(".env")
if env.exists():
    for line in env.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())

from financial_app.server import main  # noqa: E402

main()
