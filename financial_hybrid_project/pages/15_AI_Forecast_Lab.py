import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from src.auth_manager import ensure_logged_in
from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_liquidity_df
)
from src.ai_forecast import run_forecast
from src.ui_theme import inject_global_css, kpi_card
# Inject global CSS theme
inject_global_css()



# ------------------------------
# AUTH CHECK
# ------------------------------
ensure_logged_in()

st.title("🔮 AI Forecasting Lab v2")
st.write("Advanced ML-powered forecasting using Linear, Random Forest, LSTM & Hybrid Ensemble.")


# ------------------------------
# Dataset selection
# ------------------------------
dataset = st.selectbox(
    "Select dataset",
    ["USA CPI", "India CPI", "USA Liquidity", "India Liquidity"]
)

if dataset == "USA CPI":
    df = get_usa_cpi_df().copy()
    value_col = "CPI"
elif dataset == "India CPI":
    df = get_india_cpi_df().copy()
    value_col = "CPI"
elif dataset == "USA Liquidity":
    df = get_liquidity_df().copy()
    value_col = "USA_Liquidity"
else:
    df = get_liquidity_df().copy()
    value_col = "India_Liquidity"


df["Date"] = pd.to_datetime(df["Date"])
df = df.dropna().sort_values("Date")

# ------------------------------
# Controls
# ------------------------------
col1, col2 = st.columns(2)

with col1:
    model_name = st.selectbox(
        "Forecasting Model",
        ["Linear Regression", "Random Forest", "LSTM", "Hybrid Ensemble"]
    )

with col2:
    horizon = st.slider(
        "Forecast Horizon (months)",
        min_value=6,
        max_value=36,
        value=12
    )

# ------------------------------
# Run forecast
# ------------------------------
preds = run_forecast(df, value_col, model_name, horizon)

# Future dates
last_date = df["Date"].iloc[-1]
future_dates = pd.date_range(last_date, periods=horizon+1, freq="M")[1:]

# ------------------------------
# Visualization
# ------------------------------
st.subheader("📈 Forecast Output")

fig = go.Figure()

# Historical line
fig.add_trace(go.Scatter(
    x=df["Date"],
    y=df[value_col],
    mode="lines",
    name="Historical",
    line=dict(color="white", width=3)
))

# Forecast line
fig.add_trace(go.Scatter(
    x=future_dates,
    y=preds,
    mode="lines+markers",
    name="Forecast",
    line=dict(color="cyan", width=3)
))

fig.update_layout(
    template="plotly_dark",
    height=500,
    margin=dict(l=10, r=10, t=40, b=10)
)

st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# Forecast Table
# ------------------------------
st.subheader("📄 Forecast Table")
forecast_df = pd.DataFrame({"Date": future_dates, "Forecast": preds})
st.dataframe(forecast_df)

# ------------------------------
# Metrics
# ------------------------------
with st.expander("📏 Model Notes & Limitations"):
    st.write("""
    - **Linear Regression:** Good for trend-following  
    - **Random Forest:** Captures non-linear macro behaviour  
    - **LSTM (light):** Captures long-term smoothing  
    - **Hybrid:** Best balance of accuracy & robustness  
    """)
