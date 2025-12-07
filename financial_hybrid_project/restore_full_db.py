import pandas as pd
import sqlite3
from pathlib import Path

DB_PATH = Path("finance.db")

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

print("🔧 Restoring ALL tables...")

# ---------------------------
# 1. USA CPI TABLE
# ---------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS usa_cpi(
    Date TEXT,
    CPI REAL
)
""")
df_usa = pd.read_csv("data/usa_cpi.csv")
df_usa.to_sql("usa_cpi", conn, if_exists="replace", index=False)
print("✔ usa_cpi restored")

# ---------------------------
# 2. INDIA CPI TABLE
# ---------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS india_cpi(
    Date TEXT,
    CPI REAL,
    Food REAL,
    Fuel REAL,
    Core REAL
)
""")
df_india = pd.read_csv("data/india_cpi.csv")
df_india.to_sql("india_cpi", conn, if_exists="replace", index=False)
print("✔ india_cpi restored")

# ---------------------------
# 3. GLOBAL INFLATION
# ---------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS global_inflation(
    Year INTEGER,
    Country TEXT,
    Inflation REAL
)
""")
df_global = pd.read_csv("data/global_inflation.csv")
df_global.to_sql("global_inflation", conn, if_exists="replace", index=False)
print("✔ global_inflation restored")

# ---------------------------
# 4. LIQUIDITY TABLE
# ---------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS liquidity(
    Date TEXT,
    USA_Liquidity REAL,
    India_Liquidity REAL
)
""")
df_liq = pd.read_csv("data/liquidity.csv")
df_liq.to_sql("liquidity", conn, if_exists="replace", index=False)
print("✔ liquidity restored")

# ---------------------------
# 5. SNAPSHOTS TABLE
# ---------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    dataset TEXT,
    row_count INTEGER,
    mode TEXT,
    source TEXT
)
""")
print("✔ snapshots table ready")

conn.commit()
conn.close()

print("\n🎉 ALL DATA RESTORED SUCCESSFULLY! Run the app again.")
