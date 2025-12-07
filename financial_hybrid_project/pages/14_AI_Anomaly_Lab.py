import streamlit as st
import pandas as pd
import plotly.express as px

from src.auth_manager import ensure_logged_in
from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_liquidity_df
)
from src.ai_anomaly import detect_anomalies
from src.ui_theme import inject_global_css, kpi_card
# Inject global CSS theme
inject_global_css()

# ------------------------------
# AUTH
# ------------------------------
ensure_logged_in()

st.title("🕵️ AI Anomaly Detection Lab")
st.write(
    """
    This lab uses **Isolation Forest ML** to detect unusual spikes, drops,  
    liquidity shocks, or structural breaks in macroeconomic data.
    """
)

# ------------------------------
# SELECT DATASET
# ------------------------------
dataset = st.selectbox(
    "Choose dataset",
    ["USA CPI", "India CPI", "Liquidity (USA)", "Liquidity (India)"]
)

# ------------------------------
# LOAD DATA
# ------------------------------
if dataset == "USA CPI":
    df = get_usa_cpi_df().copy()
    value_col = "CPI"

elif dataset == "India CPI":
    df = get_india_cpi_df().copy()
    value_col = "CPI"

elif dataset == "Liquidity (USA)":
    df = get_liquidity_df().copy()
    value_col = "USA_Liquidity"

elif dataset == "Liquidity (India)":
    df = get_liquidity_df().copy()
    value_col = "India_Liquidity"

# Basic validation
if df is None or not isinstance(df, pd.DataFrame):
    st.error("Dataset unavailable")
    st.stop()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.dropna()

# ------------------------------
# RUN ANOMALY DETECTION
# ------------------------------
result = detect_anomalies(df, value_col)

if result is None:
    st.error("Not enough data to detect anomalies.")
    st.stop()

# Split anomalies & normals
anomalies = result[result["anomaly"] == -1]
normal = result[result["anomaly"] == 1]

# ------------------------------
# PLOT RESULTS
# ------------------------------
st.subheader("📉 Anomaly Plot")

fig = px.scatter(
    normal,
    x="Date",
    y=value_col,
    opacity=0.4,
    title=f"Anomaly Detection — {dataset}",
    labels={value_col: dataset},
)

fig.add_scatter(
    x=anomalies["Date"],
    y=anomalies[value_col],
    mode="markers",
    marker=dict(color="red", size=10),
    name="Anomaly"
)

fig.update_layout(
    template="plotly_dark",
    height=500,
    margin=dict(l=10, r=10, t=50, b=10)
)

st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# SHOW ANOMALY TABLE
# ------------------------------
st.subheader("🛑 Detected Anomalies")

if anomalies.empty:
    st.success("No anomalies found — data looks stable.")
else:
    st.dataframe(anomalies[["Date", value_col, "score"]])

# ------------------------------
# INFO
# ------------------------------
with st.expander("ℹ How Isolation Forest works"):
    st.write(
        """
        - Learns the **normal distribution** of macroeconomic data  
        - Points that lie far outside this structure → anomaly  
        - Great for:
          - Inflation shocks  
          - Liquidity crashes  
          - Unusual policy-driven movements  
        """
    )
