import streamlit as st
from src.auth_manager import validate_user, login_user, create_admin, is_logged_in, logout_user
from src.ui_theme import inject_global_css, kpi_card

st.title("🔐 Login Portal")

tab_login, tab_admin = st.tabs(["Login", "Admin Setup"])

# Inject global CSS theme
inject_global_css()


# ------------------------------
# LOGIN TAB
# ------------------------------
with tab_login:
    st.subheader("User Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = validate_user(username, password)
        if user:
            login_user(username)
            st.success("✔ Login successful!")
            st.rerun()
        else:
            st.error("❌ Invalid username or password.")


# ------------------------------
# ADMIN SETUP TAB
# ------------------------------
with tab_admin:
    st.subheader("Create / Reset Admin Account")

    admin_user = st.text_input("Admin Username", key="admin_user")
    admin_pass = st.text_input("Admin Password", type="password", key="admin_pass")

    if st.button("Save Admin Account"):
        if not admin_user or not admin_pass:
            st.warning("Both fields are required.")
        else:
            if create_admin(admin_user, admin_pass):
                st.success("✔ Admin account created or updated successfully!")
            else:
                st.error("❌ Failed to update admin account.")


# ------------------------------
# LOGOUT BUTTON (if logged in)
# ------------------------------
if is_logged_in():
    if st.button("Logout"):
        logout_user()
