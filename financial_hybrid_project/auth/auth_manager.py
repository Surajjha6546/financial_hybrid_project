import json
import os
import streamlit as st
from werkzeug.security import generate_password_hash, check_password_hash

USERS_FILE = "users.json"

# ---------------------------------------------
# Load/save helpers
# ---------------------------------------------

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(data):
    with open(USERS_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------------------------------------------
# Core functions
# ---------------------------------------------

def ensure_admin_exists():
    """Creates default admin on first launch."""
    users = load_users()
    if "admin" not in users:
        users["admin"] = {
            "password": generate_password_hash("admin123"),
            "role": "admin"
        }
        save_users(users)

def authenticate(username, password):
    users = load_users()
    if username in users and check_password_hash(users[username]["password"], password):
        return True, users[username].get("role", "user")
    return False, None

def require_login():
    """Protect pages. Redirect user if not logged in."""
    if "logged_in" not in st.session_state or not st.session_state.logged_in:
        st.warning("Please login from the Login page first.")
        st.stop()

def login_user(username, role):
    st.session_state.logged_in = True
    st.session_state.username = username
    st.session_state.role = role

def logout_user():
    for key in ["logged_in", "username", "role"]:
        if key in st.session_state:
            del st.session_state[key]

# ---------------------------------------------
# Admin-only create new user
# ---------------------------------------------
def create_user(username, password, role="user"):
    users = load_users()
    if username in users:
        return False, "Username already exists."

    users[username] = {
        "password": generate_password_hash(password),
        "role": role
    }

    save_users(users)
    return True, "User created successfully."
