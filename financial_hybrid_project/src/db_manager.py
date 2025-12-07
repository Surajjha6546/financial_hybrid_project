import sqlite3
import pandas as pd
import os

DB_PATH = "finance.db"

# ============================================================
# 1) CONNECT
# ============================================================
def connect_db():
    """Return DB connection."""
    return sqlite3.connect(DB_PATH, check_same_thread=False)


# ============================================================
# 2) INITIALIZE ALL TABLES
# ============================================================
def init_db():
    conn = connect_db()
    cur = conn.cursor()

    # USERS
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    # USA CPI
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usa_cpi (
            Date TEXT NOT NULL,
            CPI REAL NOT NULL
        )
    """)

    # INDIA CPI
    cur.execute("""
        CREATE TABLE IF NOT EXISTS india_cpi (
            Date TEXT NOT NULL,
            CPI REAL,
            Food REAL,
            Fuel REAL,
            Core REAL
        )
    """)

    # GLOBAL INFLATION
    cur.execute("""
        CREATE TABLE IF NOT EXISTS global_inflation (
            Year INTEGER,
            Country TEXT,
            Inflation REAL
        )
    """)

    # LIQUIDITY
    cur.execute("""
        CREATE TABLE IF NOT EXISTS liquidity (
            Date TEXT NOT NULL,
            USA_Liquidity REAL,
            India_Liquidity REAL
        )
    """)

    # SNAPSHOTS
    cur.execute("""
        CREATE TABLE IF NOT EXISTS snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            dataset TEXT,
            row_count INTEGER,
            mode TEXT,
            source TEXT
        )
    """)

    conn.commit()
    conn.close()


# ============================================================
# 3) CLEAR + SEED TABLES (used by restore scripts)
# ============================================================
def clear_table(table):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {table}")
    conn.commit()
    conn.close()


def seed_usa_cpi(df: pd.DataFrame):
    clear_table("usa_cpi")
    conn = connect_db()
    df.to_sql("usa_cpi", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()


def seed_india_cpi(df: pd.DataFrame):
    clear_table("india_cpi")
    conn = connect_db()
    df.to_sql("india_cpi", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()


def seed_global_inflation(df: pd.DataFrame):
    clear_table("global_inflation")
    conn = connect_db()
    df.to_sql("global_inflation", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()


def seed_liquidity(df: pd.DataFrame):
    clear_table("liquidity")
    conn = connect_db()
    df.to_sql("liquidity", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()


# ============================================================
# 4) GET FUNCTIONS — used by all pages
# ============================================================
def get_usa_cpi_df():
    conn = connect_db()
    try:
        df = pd.read_sql("SELECT Date, CPI FROM usa_cpi ORDER BY Date", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


def get_india_cpi_df():
    conn = connect_db()
    try:
        df = pd.read_sql("SELECT Date, CPI, Food, Fuel, Core FROM india_cpi ORDER BY Date", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


def get_global_inflation_df():
    conn = connect_db()
    try:
        df = pd.read_sql("SELECT Year, Country, Inflation FROM global_inflation ORDER BY Year", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


def get_liquidity_df():
    conn = connect_db()
    try:
        df = pd.read_sql("SELECT Date, USA_Liquidity, India_Liquidity FROM liquidity ORDER BY Date", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


# ============================================================
# 5) SAFE SQL EXECUTOR (Used in Query Engine)
# ============================================================
def run_sql_query(query: str):
    """Runs safe SELECT-only SQL queries."""
    forbidden = ["insert", "update", "delete", "drop", "alter", "truncate", ";"]

    check = query.lower().strip()
    for bad in forbidden:
        if bad in check:
            return None, f"❌ Unsafe SQL blocked: '{bad}' detected."

    try:
        conn = connect_db()
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df, None
    except Exception as e:
        return None, str(e)


# ============================================================
# 6) SNAPSHOT SAVE (required for reporting + versioning)
# ============================================================
def save_snapshot(dataset: str, row_count: int, mode: str, source: str):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO snapshots (timestamp, dataset, row_count, mode, source) VALUES "
        "(datetime('now'), ?, ?, ?, ?)",
        (dataset, row_count, mode, source)
    )
    conn.commit()
    conn.close()


# ============================================================
# AUTO-INITIALIZE DATABASE
# ============================================================
init_db()
