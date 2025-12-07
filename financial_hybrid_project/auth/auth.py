import streamlit as st

def is_logged_in() -> bool:
    """
    Returns True if the user is logged in.
    We support both 'logged_in' and 'authenticated' flags
    so we don't break older pages.
    """
    return bool(
        st.session_state.get("logged_in")
        or st.session_state.get("authenticated")
    )

def require_login():
    """
    Call this at the TOP of every protected page.
    If not logged in, stops the page.
    """
    if not is_logged_in():
        st.warning("Please login from the Login page first.")
        st.stop()
