import sqlite3

conn = sqlite3.connect("finance.db")
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cur.fetchall()

print("TABLES:", tables)

for t in tables:
    print("\n---", t[0], "---")
    cur.execute(f"PRAGMA table_info({t[0]})")
    print(cur.fetchall())

conn.close()
