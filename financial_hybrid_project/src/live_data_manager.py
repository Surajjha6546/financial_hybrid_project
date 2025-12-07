import pandas as pd
import requests
from datetime import datetime
from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_liquidity_df,
)

def get_usa_cpi_smart():
    """
    Unified loader:
    1) Try live API
    2) If fails → return None (caller will fallback to DB)
    """
    try:
        df = get_usa_cpi_live_smart()   # your existing live loader
        if df is not None and len(df) > 0:
            return df
        return None
    except:
        return None

# -------------------------------------------------------------------
# Helper: Safe CSV Loader
# -------------------------------------------------------------------
def _safe_csv_load(path, required_cols=None):
    try:
        df = pd.read_csv(path)
        if len(df) == 0:
            return None

        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])

        if required_cols:
            for col in required_cols:
                if col not in df.columns:
                    df[col] = None

        return df
    except:
        return None


# -------------------------------------------------------------------
# Helper: Real API Loader (placeholder)
# -------------------------------------------------------------------
def _safe_api_load(url, required_cols=None):
    try:
        r = requests.get(url, timeout=3)
        if r.status_code != 200:
            return None

        data = r.json()
        df = pd.DataFrame(data)

        if len(df) == 0:
            return None

        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])

        if required_cols:
            for col in required_cols:
                if col not in df.columns:
                    df[col] = None

        return df
    except:
        return None


# -------------------------------------------------------------------
# 1) USA CPI — full smart loader
# -------------------------------------------------------------------
def get_usa_cpi_live_smart():
    """
    Priority:
        1. API (NOT active yet — placeholder)
        2. CSV: data/usa_cpi.csv
        3. DB fallback
        4. Empty DF with required columns
    """

    REQUIRED = ["Date", "CPI"]

    # 1) Placeholder API
    api_df = _safe_api_load(
        url="https://fake-api.com/usa_cpi",
        required_cols=REQUIRED
    )
    if api_df is not None:
        return api_df

    # 2) CSV
    csv_df = _safe_csv_load(
        "data/usa_cpi.csv",
        required_cols=REQUIRED
    )
    if csv_df is not None:
        return csv_df

    # 3) DB
    db_df = get_usa_cpi_df()
    if db_df is not None and len(db_df) > 0:
        return db_df

    # 4) Empty fallback
    return pd.DataFrame(columns=REQUIRED)


# -------------------------------------------------------------------
# 2) India CPI — smart loader
# -------------------------------------------------------------------
def get_india_cpi_live_smart():
    """
    Required columns:
        Date, CPI, Food, Fuel, Core
    """

    REQUIRED = ["Date", "CPI", "Food", "Fuel", "Core"]

    # 1) Placeholder API
    api_df = _safe_api_load(
        url="https://fake-api.com/india_cpi",
        required_cols=REQUIRED
    )
    if api_df is not None:
        return api_df

    # 2) CSV
    csv_df = _safe_csv_load(
        "data/india_cpi_live.csv",
        required_cols=REQUIRED
    )
    if csv_df is not None:
        return csv_df

    # 3) DB
    db_df = get_india_cpi_df()
    if db_df is not None and len(db_df) > 0:
        return db_df

    # 4) Empty fallback
    return pd.DataFrame(columns=REQUIRED)


# -------------------------------------------------------------------
# 3) Liquidity — smart loader
# -------------------------------------------------------------------
def get_liquidity_live_smart():
    """
    Required columns:
        Date, USA_Liquidity, India_Liquidity
    """

    REQUIRED = ["Date", "USA_Liquidity", "India_Liquidity"]

    # 1) Placeholder API
    api_df = _safe_api_load(
        url="https://fake-api.com/liquidity",
        required_cols=REQUIRED
    )
    if api_df is not None:
        return api_df

    # 2) CSV fallback
    csv_df = _safe_csv_load(
        "data/liquidity.csv",
        required_cols=REQUIRED
    )
    if csv_df is not None:
        return csv_df

    # 3) DB fallback
    db_df = get_liquidity_df()
    if db_df is not None and len(db_df) > 0:
        return db_df

    # 4) Return valid empty DF
    return pd.DataFrame(columns=REQUIRED)


# -------------------------------------------------------------------
# 4) Global Inflation — smart loader
# -------------------------------------------------------------------
def get_global_inflation_live_smart():
    """
    Required columns: Year, Country, Inflation
    """

    REQUIRED = ["Year", "Country", "Inflation"]

    # 1) Placeholder API
    api_df = _safe_api_load(
        url="https://fake-api.com/global_inflation",
        required_cols=REQUIRED
    )
    if api_df is not None:
        return api_df

    # 2) CSV fallback
    try:
        df_csv = pd.read_csv("data/global_inflation_live.csv")
        if len(df_csv) > 0:
            return df_csv
    except:
        pass

    # 3) DB fallback
    try:
        from src.db_manager import get_global_inflation_df
        df_db = get_global_inflation_df()
        if df_db is not None and len(df_db) > 0:
            return df_db
    except:
        pass

    # 4) Empty fallback
    return pd.DataFrame(columns=REQUIRED)



# -------------------------------------------------------------------
# Debug helper (optional)
# -------------------------------------------------------------------
def debug_info():
    """Returns a quick health check for all loaders."""
    return {
        "USA_CPI_Live": len(get_usa_cpi_live_smart()),
        "India_CPI_Live": len(get_india_cpi_live_smart()),
        "Liquidity_Live": len(get_liquidity_live_smart()),
    }
