import sqlite3
from src.db_manager import DB_PATH

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Check if role column exists
cur.execute("PRAGMA table_info(users)")
columns = [row[1] for row in cur.fetchall()]
print("Users Table Columns:", columns)

if "role" not in columns:
    print("Adding role column...")
    cur.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
    conn.commit()
    print("Role column added successfully!")

conn.close()
