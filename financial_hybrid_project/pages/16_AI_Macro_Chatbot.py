import streamlit as st
import plotly.express as px
import pandas as pd

from src.auth_manager import ensure_logged_in
from src.ai_macro_agent import ai_macro_agent

ensure_logged_in()
from src.ui_theme import inject_global_css, kpi_card
# Inject global CSS theme
inject_global_css()

st.title("🧠 AI Macro Analyst Chatbot")
st.write("Ask anything about CPI, Liquidity, Global Inflation, Correlations, YoY, Trends.")

# Maintain conversation
if "history" not in st.session_state:
    st.session_state.history = []

query = st.chat_input("Ask a question about macroeconomics...")

if query:
    st.session_state.history.append(("user", query))

    result = ai_macro_agent(query)
    st.session_state.history.append(("bot", result))


# DISPLAY CHAT
for sender, msg in st.session_state.history:
    if sender == "user":
        st.chat_message("user").write(msg)
    else:
        st.chat_message("assistant").write(msg["content"])

        # optional chart if returned
        if msg.get("data") is not None and isinstance(msg["data"], pd.DataFrame):
            try:
                df = msg["data"]
                if "Date" in df.columns:
                    fig = px.line(df, x="Date", y=df.columns[1:])
                    st.plotly_chart(fig, use_container_width=True)
            except:
                pass
