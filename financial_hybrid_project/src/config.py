"""Config: API keys, paths, constants."""

import os
from pathlib import Path

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Path to data folder
DATA_DIR = BASE_DIR / "data"

# FRED API key (leave empty if you don't have one)
FRED_API_KEY = os.getenv("FRED_API_KEY", "")

# FRED Series ID for USA CPI
FRED_CPI_SERIES_ID = "CPIAUCSL"
