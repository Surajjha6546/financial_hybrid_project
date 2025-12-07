"""Live API fetch functions (FRED)."""

import requests
import pandas as pd
from .config import FRED_API_KEY, FRED_CPI_SERIES_ID


class LiveDataError(Exception):
    """Custom exception for live API failures."""
    pass


def fetch_usa_cpi_live() -> pd.DataFrame:
    """
    Fetch USA CPI from FRED API.
    Returns a pandas DataFrame with columns: Date, CPI.
    Raises LiveDataError on failure.
    """
    if not FRED_API_KEY:
        raise LiveDataError("FRED_API_KEY not set in config.py")

    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": FRED_CPI_SERIES_ID,
        "api_key": FRED_API_KEY,
        "file_type": "json",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
    except Exception as e:
        raise LiveDataError(f"Request error: {e}")

    if response.status_code != 200:
        raise LiveDataError(f"HTTP Error {response.status_code}: {response.text[:200]}")

    data = response.json().get("observations", [])
    if not data:
        raise LiveDataError("No observations returned from API")

    df = pd.DataFrame(data)
    df["Date"] = pd.to_datetime(df["date"])
    df["CPI"] = pd.to_numeric(df["value"], errors="coerce")
    df = df[["Date", "CPI"]].dropna().sort_values("Date")

    return df
