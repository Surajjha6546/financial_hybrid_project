import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

from src.auth_manager import require_login
from src.db_manager import (
    get_india_cpi_df,
    get_usa_cpi_df,
    get_liquidity_df,
)
from src.risk_model import compute_risk_score
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

# ---------------- AUTH ----------------
require_login()

st.title("⚠️ Comprehensive Risk Analysis Dashboard")

# ---------------- LOAD DATA ----------------
df_india = get_india_cpi_df().copy()
df_usa = get_usa_cpi_df().copy()
df_liq = get_liquidity_df().copy()

# Ensure datetime
for df in (df_india, df_usa, df_liq):
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df.dropna(subset=["Date"], inplace=True)
    df.sort_values("Date", inplace=True)

# ---------------- DEFAULT SANITY CHECK ----------------
if df_india.empty or df_usa.empty or df_liq.empty:
    st.error("Dataset missing. Please check the database.")
    st.stop()

# ---------------- MERGE FOR HEATMAP ----------------
df_heat = (
    df_india[["Date", "CPI"]].rename(columns={"CPI": "CPI_India"})
    .merge(df_usa[["Date", "CPI"]].rename(columns={"CPI": "CPI_USA"}), on="Date", how="outer")
    .merge(df_liq, on="Date", how="outer")
)

df_heat.sort_values("Date", inplace=True)
df_heat["Year"] = df_heat["Date"].dt.year
df_heat["Month"] = df_heat["Date"].dt.month

# ---------------- TABS ----------------
tab_overview, tab_gauge, tab_heat, tab_scatter, tab_decomp = st.tabs(
    [
        "📊 Overview Metrics",
        "🎯 Risk Gauge",
        "🔥 Heatmap",
        "📉 Scatter Relationships",
        "🧩 Risk Decomposition",
    ]
)

# =====================================================================
# TAB 1 — OVERVIEW METRICS
# =====================================================================
with tab_overview:
    st.subheader("📌 Key Risk Indicators")

    latest_date = df_heat["Date"].max()
    row = df_heat[df_heat["Date"] == latest_date].iloc[0]

    cpi_score = row["CPI_India"] if not np.isnan(row["CPI_India"]) else 0
    liq_score = row["India_Liquidity"] if not np.isnan(row["India_Liquidity"]) else 0
    vol_score = abs(cpi_score - liq_score) * 0.4
    rate_score = cpi_score * 0.3

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🇮🇳 CPI (India)", f"{cpi_score:.2f}")
    col2.metric("💧 Liquidity (India)", f"{liq_score:.2f}")
    col3.metric("📉 Volatility Est.", f"{vol_score:.2f}")
    col4.metric("💸 Rate Pressure", f"{rate_score:.2f}")

    st.info("⚙ These metrics are auto-synced with the DB and update when datasets update.")

# =====================================================================
# TAB 2 — RISK GAUGE
# =====================================================================
with tab_gauge:
    st.subheader("🎯 Composite Risk Gauge")

    c1, c2 = st.columns(2)

    with c1:
        cpi = st.slider("CPI / Inflation Risk", 0, 100, int(cpi_score), 1)
        liq = st.slider("Liquidity Tightness Risk", 0, 100, int(liq_score), 1)

    with c2:
        vol = st.slider("Volatility Risk", 0, 100, int(vol_score), 1)
        rate = st.slider("Interest Rate Pressure", 0, 100, int(rate_score), 1)

    # Weights
    w_cpi = 0.4
    w_liq = 0.3
    w_vol = 0.2
    w_rate = 0.1

    score = compute_risk_score(cpi, liq, vol, rate, w_cpi, w_liq, w_vol, w_rate)

    st.metric("Final Risk Score", f"{score:.2f}")

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": "Systemic Economic Risk"},
            gauge={
                "axis": {"range": [0, 100]},
                "steps": [
                    {"range": [0, 40], "color": "green"},
                    {"range": [40, 70], "color": "gold"},
                    {"range": [70, 100], "color": "red"},
                ],
                "bar": {"color": "black"},
            },
        )
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================================
# TAB 3 — HEATMAP
# =====================================================================
with tab_heat:
    st.subheader("🔥 Monthly Economic Heatmap")

    df_heat["Risk_Index"] = (
        df_heat["CPI_India"].fillna(0) * 0.5 +
        df_heat["India_Liquidity"].fillna(0) * 0.5
    )

    pivot = df_heat.pivot_table(
        index="Year", columns="Month", values="Risk_Index", aggfunc="mean"
    )

    fig_h = px.imshow(
        pivot,
        text_auto=True,
        color_continuous_scale="RdYlGn_r",
        title="Economic Heatmap (India CPI + Liquidity Combined)",
    )

    st.plotly_chart(fig_h, use_container_width=True)

# =====================================================================
# TAB 4 — SCATTER RELATIONSHIPS
# =====================================================================
with tab_scatter:
    st.subheader("📉 CPI vs Liquidity Relationship")

    scatter_df = df_heat.dropna(subset=["CPI_India", "India_Liquidity"]).copy()

    fig_scatter = px.scatter(
        scatter_df,
        x="CPI_India",
        y="India_Liquidity",
        trendline="ols",
        hover_data=["Date"],
        title="CPI vs Liquidity (India)",
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# =====================================================================
# TAB 5 — RISK DECOMPOSITION
# =====================================================================
with tab_decomp:
    st.subheader("🧩 Component Breakdown")

    components = {
        "Inflation Pressure": cpi_score * 0.4,
        "Liquidity Stress": liq_score * 0.3,
        "Volatility": vol_score * 0.2,
        "Rate Pressure": rate_score * 0.1,
    }

    df_comp = pd.DataFrame(
        {"Component": list(components.keys()), "Score": list(components.values())}
    )

    fig_bar = px.bar(
        df_comp, x="Component", y="Score",
        title="Risk Component Breakdown",
        color="Score", color_continuous_scale="RdYlGn_r",
    )

    st.plotly_chart(fig_bar, use_container_width=True)

st.success("✅ Risk Analysis loaded successfully.")
