import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_liquidity_df
)
from src.live_data_manager import get_liquidity_live_smart
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

# ------------------------------
# TITLE
# ------------------------------
st.title("💧 Liquidity Intelligence Dashboard")

# ------------------------------
# AUTH CHECK
# ------------------------------
from src.auth_manager import ensure_logged_in
ensure_logged_in()


# ============================================================================
# 1) SELECT DATA MODE
# ============================================================================
mode = st.radio(
    "Select data mode:",
    ["Offline (Database)", "Online (Live API)"],
    horizontal=True
)

# ============================================================================
# 2) LOAD LIQUIDITY DATA
# ============================================================================
if mode.startswith("Offline"):
    df_liq = get_liquidity_df()
else:
    df_live = get_liquidity_live_smart()
    if df_live is None or len(df_live) == 0:
        st.warning("⚠ Live API unavailable — using offline database.")
        df_liq = get_liquidity_df()
    else:
        df_liq = df_live

if df_liq is None or not isinstance(df_liq, pd.DataFrame):
    st.error("❌ Liquidity dataset missing.")
    st.stop()

df_liq = df_liq.copy()
df_liq["Date"] = pd.to_datetime(df_liq["Date"], errors="coerce")
df_liq = df_liq.dropna().sort_values("Date")


# ============================================================================
# 3) LOAD CPI (USA + INDIA)
# ============================================================================
df_usa = get_usa_cpi_df().copy()
df_ind = get_india_cpi_df().copy()

df_usa["Date"] = pd.to_datetime(df_usa["Date"], errors="coerce")
df_ind["Date"] = pd.to_datetime(df_ind["Date"], errors="coerce")

df_usa = df_usa.dropna().sort_values("Date").rename(columns={"CPI": "CPI_USA"})
df_ind = df_ind.dropna().sort_values("Date").rename(columns={"CPI": "CPI_India"})

# ============================================================================
# 4) MERGE ALL DATASETS
# ============================================================================
df_merge = (
    df_liq
    .merge(df_usa[["Date", "CPI_USA"]], on="Date", how="left")
    .merge(df_ind[["Date", "CPI_India"]], on="Date", how="left")
)

df_merge = df_merge.dropna(subset=["USA_Liquidity", "India_Liquidity"]).reset_index(drop=True)


# ============================================================================
# 5) KPI CARDS
# ============================================================================
col1, col2, col3 = st.columns(3)

latest = df_merge.iloc[-1]

col1.metric("USA Liquidity (Latest)", f"{latest['USA_Liquidity']}")
col2.metric("India Liquidity (Latest)", f"{latest['India_Liquidity']}")
trend = "⬆️ Rising" if latest["USA_Liquidity"] > df_merge["USA_Liquidity"].iloc[-2] else "⬇️ Falling"
col3.metric("Liquidity Trend", trend)


# ============================================================================
# 6) TABS LAYOUT
# ============================================================================
tab_dual, tab_corr, tab_trend, tab_raw = st.tabs(
    ["📉 Liquidity vs CPI", "📊 Correlation Heatmap", "📈 Trendline Analysis", "📄 Raw Data"]
)


# ============================================================
# TAB 1 — Dual Axis Liquidity vs CPI
# ============================================================
with tab_dual:
    st.subheader("📉 Dual-Axis Liquidity vs CPI (USA / India)")

    country = st.selectbox("Select Country", ["USA", "India"])

    y_liq_col = f"{country}_Liquidity"
    y_cpi_col = f"CPI_{country}"

    fig = go.Figure()

    # Liquidity line
    fig.add_trace(go.Scatter(
        x=df_merge["Date"], y=df_merge[y_liq_col],
        name="Liquidity", line=dict(color="royalblue", width=3)
    ))

    # CPI on second axis
    fig.add_trace(go.Scatter(
        x=df_merge["Date"], y=df_merge[y_cpi_col],
        name="CPI", yaxis="y2", line=dict(color="firebrick", width=3)
    ))

    fig.update_layout(
        title=f"{country} Liquidity vs CPI",
        xaxis=dict(title="Date"),
        yaxis=dict(title="Liquidity"),
        yaxis2=dict(title="CPI", overlaying="y", side="right"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        template="plotly_dark",
        height=450,
    )

    st.plotly_chart(fig, use_container_width=True)


# ============================================================
# TAB 2 — Correlation Heatmap
# ============================================================
with tab_corr:
    st.subheader("📊 Liquidity–CPI Correlation Matrix")

    cols = ["USA_Liquidity", "India_Liquidity", "CPI_USA", "CPI_India"]

    corr = df_merge[cols].corr()

    fig_corr = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="RdBu_r",
        title="Liquidity ↔ CPI Correlation Heatmap",
    )
    fig_corr.update_layout(template="plotly_dark")

    st.plotly_chart(fig_corr, use_container_width=True)


# ============================================================
# TAB 3 — Trendline
# ============================================================
with tab_trend:
    st.subheader("📈 Liquidity Trendline (Regression)")

    fig_trend = px.scatter(
        df_merge,
        x="Date",
        y=y_liq_col,
        trendline="ols",
        title=f"{country} Liquidity Trend with Regression"
    )
    fig_trend.update_layout(template="plotly_dark", height=450)

    st.plotly_chart(fig_trend, use_container_width=True)


# ============================================================
# TAB 4 — RAW DATA
# ============================================================
with tab_raw:
    st.subheader("📄 Raw Merged Data")
    st.dataframe(df_merge)
