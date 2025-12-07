import sqlite3

conn = sqlite3.connect("finance.db")
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cur.fetchall()

print("\n📌 TABLES IN DATABASE:")
for t in tables:
    print(" -", t[0])

print("\n")

# Check row counts
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM {t[0]}")
    count = cur.fetchone()[0]
    print(f"{t[0]} → {count} rows")

conn.close()
