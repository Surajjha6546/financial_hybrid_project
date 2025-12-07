import sqlite3
import pandas as pd
from pathlib import Path

from src.live_data_manager import fetch_usa_cpi_live, fetch_liquidity_live

DB_PATH = Path("finance.db")
DATA_DIR = Path("data")

def get_conn():
    return sqlite3.connect(DB_PATH)

def table_empty(conn, table_name):
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT COUNT(*) FROM {table_name}")
        return cur.fetchone()[0] == 0
    except:
        return True

def restore_usa_cpi(conn):
    print("🔧 Checking usa_cpi...")
    if not table_empty(conn, "usa_cpi"):
        print("✔ usa_cpi already filled")
        return

    # Try live fetch
    live = fetch_usa_cpi_live()
    if live is not None:
        print(f"✔ Using LIVE USA CPI ({len(live)} rows)")
        live["Date"] = live["Date"].dt.strftime("%Y-%m-%d")
        live.to_sql("usa_cpi", conn, if_exists="append", index=False)
        return

    # Fallback CSV
    csv_path = DATA_DIR / "usa_cpi.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"✔ Using CSV usa_cpi ({len(df)} rows)")
        df.to_sql("usa_cpi", conn, if_exists="append", index=False)
    else:
        print("❌ No usa_cpi data found (live & CSV missing).")

def restore_liquidity(conn):
    print("🔧 Checking liquidity...")
    if not table_empty(conn, "liquidity"):
        print("✔ liquidity already filled")
        return

    # Try live
    live = fetch_liquidity_live()
    if live is not None:
        print(f"✔ Using LIVE liquidity ({len(live)} rows)")
        live.to_sql("liquidity", conn, if_exists="append", index=False)
        return

    # Fallback CSV
    csv_path = DATA_DIR / "liquidity.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"✔ Using CSV liquidity ({len(df)} rows)")
        df.to_sql("liquidity", conn, if_exists="append", index=False)
    else:
        print("❌ No liquidity data found (live & CSV missing).")

def main():
    conn = get_conn()
    restore_usa_cpi(conn)
    restore_liquidity(conn)
    conn.close()
    print("\n🎉 Missing tables restored.")

if __name__ == "__main__":
    main()
