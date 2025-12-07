import sqlite3

conn = sqlite3.connect("finance.db")
c = conn.cursor()

# Recreate users table
c.execute("DROP TABLE IF EXISTS users")

c.execute("""
CREATE TABLE users (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

# Insert default admin
c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
          ("admin", "admin", "admin"))

conn.commit()
conn.close()

print("Auth DB reset complete!")
