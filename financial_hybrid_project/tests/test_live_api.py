"""Functions to fetch live data from APIs (e.g., FRED)."""

import requests
from .config import FRED_API_KEY

def fetch_usa_cpi_from_fred(series_id: str = 'CPIAUCSL'):
    """Fetch USA CPI from FRED. Returns JSON or raises Exception."""
    if not FRED_API_KEY:
        raise RuntimeError('FRED_API_KEY is not set in config.py')

    url = 'https://api.stlouisfed.org/fred/series/observations'
    params = {
        'series_id': series_id,
        'api_key': FRED_API_KEY,
        'file_type': 'json',
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()
