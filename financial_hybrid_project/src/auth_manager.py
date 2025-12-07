import streamlit as st
import sqlite3
import hashlib
import streamlit as st
import streamlit as st

def is_admin():
    return st.session_state.get("role") == "admin"

def require_admin():
    if not st.session_state.get("logged_in"):
        st.error("Please login first.")
        st.stop()
    if not is_admin():
        st.error("Admin access required.")
        st.stop()


def ensure_logged_in():
    """Redirect users to login page if not authenticated."""
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.error("Please login from the Login page first.")
        st.stop()


DB_PATH = "finance.db"

# -----------------------------
# PASSWORD HASHING
# -----------------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# -----------------------------
# CREATE USERS TABLE (SAFE)
# -----------------------------
def ensure_user_table():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)
    conn.commit()
    conn.close()

ensure_user_table()

# -----------------------------
# SESSION HELPERS
# -----------------------------
def login_user(username):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username

def logout_user():
    st.session_state["logged_in"] = False
    st.session_state["username"] = None
    st.rerun()

def is_logged_in():
    return st.session_state.get("logged_in", False)

def is_admin():
    return st.session_state.get("username") == "admin"

# -----------------------------
# VALIDATE USER LOGIN
# -----------------------------
def validate_user(username, password):
    ensure_user_table()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT password, role FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    stored_hash, role = row
    if stored_hash == hash_password(password):
        return {"username": username, "role": role}

    return None

# -----------------------------
# CREATE ADMIN ACCOUNT
# -----------------------------
def create_admin(username, password):
    ensure_user_table()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT OR REPLACE INTO users (username, password, role) VALUES (?, ?, 'admin')",
            (username, hash_password(password)),
        )
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

# -----------------------------
# REQUIRE LOGIN DECORATOR
# -----------------------------
def require_login():
    if not is_logged_in():
        st.error("🔐 Please login from the **Login** page.")
        st.stop()
