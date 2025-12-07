import sqlite3
from pathlib import Path

import pandas as pd

from src.live_data_manager import (
    fetch_usa_cpi_live,
    fetch_india_cpi_live,
    fetch_global_inflation_live,
    fetch_liquidity_live,
)

DB_PATH = Path("finance.db")
DATA_DIR = Path("data")


def get_conn():
    return sqlite3.connect(DB_PATH)


def table_row_count(conn, table_name: str) -> int:
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT COUNT(*) FROM {table_name}")
        return cur.fetchone()[0]
    except Exception:
        return 0


def ensure_tables(conn):
    cur = conn.cursor()

    # USA CPI
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS usa_cpi(
            Date TEXT,
            CPI REAL
        )
        """
    )

    # India CPI
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS india_cpi(
            Date TEXT,
            CPI REAL,
            Food REAL,
            Fuel REAL,
            Core REAL
        )
        """
    )

    # Global inflation
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS global_inflation(
            Year INTEGER,
            Country TEXT,
            Inflation REAL
        )
        """
    )

    # Liquidity
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS liquidity(
            Date TEXT,
            USA_Liquidity REAL,
            India_Liquidity REAL
        )
        """
    )

    # Snapshots
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            dataset TEXT,
            row_count INTEGER,
            mode TEXT,
            source TEXT
        )
        """
    )

    conn.commit()


def seed_usa_cpi(conn):
    print("🔧 Seeding usa_cpi ...")
    count = table_row_count(conn, "usa_cpi")
    if count > 0:
        print(f"  → Skipped (already has {count} rows)")
        return

    # 1) Try live
    df_live = fetch_usa_cpi_live()
    if df_live is not None:
        print(f"  → Using LIVE USA CPI ({len(df_live)} rows)")
        df_live["Date"] = df_live["Date"].dt.strftime("%Y-%m-%d")
        df_live.to_sql("usa_cpi", conn, if_exists="append", index=False)
        return

    # 2) Fallback to CSV
    csv_path = DATA_DIR / "usa_cpi.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"  → Using CSV {csv_path} ({len(df)} rows)")
        df.to_sql("usa_cpi", conn, if_exists="append", index=False)
    else:
        print("  ⚠ No usa_cpi live data and CSV missing.")


def seed_india_cpi(conn):
    print("🔧 Seeding india_cpi ...")
    count = table_row_count(conn, "india_cpi")
    if count > 0:
        print(f"  → Skipped (already has {count} rows)")
        return

    df_live = fetch_india_cpi_live()
    if df_live is not None:
        print(f"  → Using LIVE India CPI ({len(df_live)} rows)")
        df_live.to_sql("india_cpi", conn, if_exists="append", index=False)
        return

    csv_path = DATA_DIR / "india_cpi.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"  → Using CSV {csv_path} ({len(df)} rows)")
        df.to_sql("india_cpi", conn, if_exists="append", index=False)
    else:
        print("  ⚠ No india_cpi live data and CSV missing.")


def seed_global_inflation(conn):
    print("🔧 Seeding global_inflation ...")
    count = table_row_count(conn, "global_inflation")
    if count > 0:
        print(f"  → Skipped (already has {count} rows)")
        return

    df_live = fetch_global_inflation_live()
    if df_live is not None:
        print(f"  → Using LIVE Global Inflation ({len(df_live)} rows)")
        df_live.to_sql("global_inflation", conn, if_exists="append", index=False)
        return

    csv_path = DATA_DIR / "global_inflation.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"  → Using CSV {csv_path} ({len(df)} rows)")
        df.to_sql("global_inflation", conn, if_exists="append", index=False)
    else:
        print("  ⚠ No global_inflation live data and CSV missing.")


def seed_liquidity(conn):
    print("🔧 Seeding liquidity ...")
    count = table_row_count(conn, "liquidity")
    if count > 0:
        print(f"  → Skipped (already has {count} rows)")
        return

    df_live = fetch_liquidity_live()
    if df_live is not None:
        print(f"  → Using LIVE Liquidity ({len(df_live)} rows)")
        df_live.to_sql("liquidity", conn, if_exists="append", index=False)
        return

    csv_path = DATA_DIR / "liquidity.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"  → Using CSV {csv_path} ({len[df]} rows)")
        df.to_sql("liquidity", conn, if_exists="append", index=False)
    else:
        print("  ⚠ No liquidity live data and CSV missing.")


def main():
    conn = get_conn()
    ensure_tables(conn)

    seed_usa_cpi(conn)
    seed_india_cpi(conn)
    seed_global_inflation(conn)
    seed_liquidity(conn)

    conn.close()
    print("\n🎉 Hybrid restore complete. Rerun your Streamlit app now.")


if __name__ == "__main__":
    main()
