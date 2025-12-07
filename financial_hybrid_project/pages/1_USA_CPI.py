import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.db_manager import get_usa_cpi_df
from src.live_data_manager import get_usa_cpi_smart  # unified loader
from src.ui_theme import inject_global_css, kpi_card

st.title("USA CPI Analytics")
source = st.radio(
    "Select data source:",
    ["Offline (Database)", "Online (Live API)"],
    horizontal=True
)

# Inject global CSS theme
inject_global_css()

# ------------------------------
# AUTH (Now Correct)
# ------------------------------
from src.auth_manager import ensure_logged_in

# ------------------------------
# AUTH CHECK
# ------------------------------
ensure_logged_in()



# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------
if source.startswith("Offline"):
    df = get_usa_cpi_df()
else:
    df_live = get_usa_cpi_smart()
    if df_live is None or len(df_live) == 0:
        st.warning("⚠ Live API unavailable — using offline database.")
        df = get_usa_cpi_df()
    else:
        df = df_live.copy()

if df is None or not isinstance(df, pd.DataFrame) or df.empty:
    st.error("❌ USA CPI dataset is empty or invalid.")
    st.stop()


# ---------------------------------------------------------
# CLEAN DATA
# ---------------------------------------------------------
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)


# ---------------------------------------------------------
# YoY CALCULATION (fixed)
# ---------------------------------------------------------
df["YoY"] = df["CPI"].pct_change() * 100


# ---------------------------------------------------------
# KPI ROW
# ---------------------------------------------------------
col1, col2, col3 = st.columns(3)

latest_cpi = df["CPI"].iloc[-1]
prev_cpi = df["CPI"].iloc[-2]
latest_yoy = df["YoY"].iloc[-1]

trend = "⬆️ Rising" if latest_cpi > prev_cpi else "⬇️ Falling"

col1.metric("Latest CPI", f"{latest_cpi:.2f}")
col2.metric("YoY Inflation", f"{latest_yoy:.2f}%")
col3.metric("Trend", trend)


# ---------------------------------------------------------
# TABS FOR SECTIONS
# ---------------------------------------------------------
tab_overview, tab_yoy, tab_forecast = st.tabs(
    ["📊 CPI Trend", "📈 YoY Inflation", "🔮 Forecast"]
)


# ---------------------------------------------------------
# TAB 1 — CPI Trend
# ---------------------------------------------------------
with tab_overview:
    st.subheader("📊 CPI Trend Over Time")

    fig = px.line(
        df,
        x="Date",
        y="CPI",
        markers=True,
        title="USA CPI Over Time",
    )
    fig.update_layout(
        template="plotly_dark",
        height=450,
        margin=dict(l=10, r=10, t=40, b=10)
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------
# TAB 2 — YoY Inflation
# ---------------------------------------------------------
with tab_yoy:
    st.subheader("📈 Year-over-Year CPI Change")

    fig_yoy = px.bar(
        df,
        x="Date",
        y="YoY",
        title="YoY Inflation (%)",
        color="YoY",
        color_continuous_scale="RdYlGn_r"
    )
    fig_yoy.update_layout(
        template="plotly_dark",
        height=450,
        margin=dict(l=10, r=10, t=40, b=10)
    )

    st.plotly_chart(fig_yoy, use_container_width=True)


# ---------------------------------------------------------
# TAB 3 — Forecast (Placeholder for Step 2 Forecasting Engine)
# ---------------------------------------------------------
with tab_forecast:
    st.subheader("🔮 CPI Forecast (Coming in Phase 2)")

    st.info("""
    The forecasting engine (ARIMA + Prophet + Regression)  
    will be integrated here in **Phase 2 – Full Forecasting**.
    """)

    sample_fig = go.Figure()
    sample_fig.add_trace(go.Scatter(
        x=df["Date"],
        y=df["CPI"],
        mode="lines",
        name="Historical CPI"
    ))

    sample_fig.update_layout(
        template="plotly_dark",
        height=350,
        margin=dict(l=10, r=10, t=10, b=10)
    )

    st.plotly_chart(sample_fig, use_container_width=True)
