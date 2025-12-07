"""Offline data loader utilities with debug info."""

import pandas as pd
from pathlib import Path
from .config import DATA_DIR


def _debug(path, df, filename):
    print(f"\n>>> DEBUG: Trying to load file: {path.resolve()}")
    print(f">>> DEBUG: Loaded columns from {filename}: {df.columns.tolist()}")


def load_csv(filename: str) -> pd.DataFrame:
    """
    Basic CSV loader.
    Auto-detects delimiter when needed.
    """
    path = Path(DATA_DIR) / filename
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    df = pd.read_csv(path, sep=None, engine="python")
    _debug(path, df, filename)
    return df


# ---------------------------------------------------
# HIGH LEVEL LOADER FUNCTIONS
# ---------------------------------------------------

def load_global_inflation() -> pd.DataFrame:
    """
    Load global inflation dataset.
    Fixes:
    - Tab-separated data
    - Single-column malformed data
    - Trims whitespace in headers/values
    """
    filename = "global_inflation.csv"
    path = Path(DATA_DIR) / filename

    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    # Auto-detect delimiter
    df = pd.read_csv(path, sep=None, engine="python")
    _debug(path, df, filename)

    # Check for the "single column" tab-separated issue
    if df.columns.size == 1:
        col = df.columns[0]
        if "\t" in col:
            df = df[col].str.split("\t", expand=True)
            df.columns = ["Year", "Country", "Inflation"]

    # Clean column names
    df.columns = df.columns.str.strip()

    # Clean data values
    if "Country" in df.columns:
        df["Country"] = df["Country"].astype(str).str.strip()

    # Force correct types
    df["Year"] = df["Year"].astype(int)
    df["Inflation"] = df["Inflation"].astype(float)

    return df


def load_india_cpi() -> pd.DataFrame:
    df = load_csv("india_cpi.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df


def load_usa_cpi_offline() -> pd.DataFrame:
    df = load_csv("usa_cpi_backup.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df


def load_liquidity() -> pd.DataFrame:
    df = load_csv("liquidity_data.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df
# ============================================================
# LIQUIDITY DATA LOADER
# ============================================================

def load_liquidity_data() -> pd.DataFrame:
    """
    Loads liquidity dataset (India + USA) from CSV.

    Expected columns:
        Date, USA_Liquidity, India_Liquidity
    """
    filepath = DATA_DIR / "liquidity_data.csv"

    df = pd.read_csv(filepath)
    df.columns = df.columns.str.strip()

    if "Date" not in df.columns:
        raise ValueError("liquidity_data.csv missing 'Date' column")

    if "USA_Liquidity" not in df.columns:
        raise ValueError("liquidity_data.csv missing 'USA_Liquidity' column")

    if "India_Liquidity" not in df.columns:
        raise ValueError("liquidity_data.csv missing 'India_Liquidity' column")

    return df
