"""Loads configuration (TMDB API key) from environment / .env file."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Look for a .env next to the project root (works whether run from source
# or from a PyInstaller-frozen exe).
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()


def has_valid_key() -> bool:
    return bool(TMDB_API_KEY) and TMDB_API_KEY != "your_tmdb_api_key_here"
