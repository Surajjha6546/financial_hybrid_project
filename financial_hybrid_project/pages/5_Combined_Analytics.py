import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.ui_theme import inject_global_css, kpi_card


# Inject global CSS theme
inject_global_css()

# ------------------------------
# AUTH CHECK
# ------------------------------
from src.auth_manager import ensure_logged_in
ensure_logged_in()

# ------------------------------
# DB IMPORTS
# ------------------------------
from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_global_inflation_df,
    get_liquidity_df
)

# ------------------------------
# LIVE IMPORTS
# ------------------------------
from src.live_data_manager import (
    get_usa_cpi_live_smart,
    get_india_cpi_live_smart,
    get_global_inflation_live_smart,
    get_liquidity_live_smart
)

# ============================================================================
# PAGE TITLE
# ============================================================================
st.title("📊 Combined Global Analytics Dashboard")
st.write("Unified CPI, Liquidity, and Global Inflation insights in one powerful dashboard.")

# ============================================================================
# MODE SELECT
# ============================================================================
mode = st.radio(
    "Data Source",
    ["Offline (Database)", "Online (Live API)"],
    horizontal=True
)

# ============================================================================
# SAFE LOADER FUNCTION
# ============================================================================
def safe_load(offline_fn, online_fn):
    if mode.startswith("Offline"):
        return offline_fn()

    df = online_fn()
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        st.warning("⚠ Live API unavailable — using offline database instead.")
        return offline_fn()

    return df.copy()

# Load datasets
df_usa = safe_load(get_usa_cpi_df, get_usa_cpi_live_smart)
df_india = safe_load(get_india_cpi_df, get_india_cpi_live_smart)
df_global = safe_load(get_global_inflation_df, get_global_inflation_live_smart)
df_liq = safe_load(get_liquidity_df, get_liquidity_live_smart)

# ============================================================================
# CLEAN DATA
# ============================================================================
def prep(df):
    if df is None or df.empty:
        return df
    df = df.copy()
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df.dropna()

df_usa = prep(df_usa)
df_india = prep(df_india)
df_global = prep(df_global)
df_liq = prep(df_liq)

# ============================================================================
# KPI CARDS
# ============================================================================
col1, col2, col3, col4 = st.columns(4)

try:
    col1.metric("USA CPI (Latest)", f"{df_usa['CPI'].iloc[-1]:.2f}")
except:
    col1.metric("USA CPI", "N/A")

try:
    col2.metric("India CPI (Latest)", f"{df_india['CPI'].iloc[-1]:.2f}")
except:
    col2.metric("India CPI", "N/A")

try:
    col3.metric("Global Inflation Sample", f"{df_global['Inflation'].mean():.2f}%")
except:
    col3.metric("Global Inflation", "N/A")

try:
    latest_liq = df_liq.iloc[-1]
    col4.metric(
        "Liquidity (USA / India)",
        f"{latest_liq['USA_Liquidity']} / {latest_liq['India_Liquidity']}"
    )
except:
    col4.metric("Liquidity", "N/A")

# ============================================================================
# TABS FOR CLEAN STRUCTURE
# ============================================================================
tab_global, tab_cpi, tab_liq, tab_corr, tab_raw = st.tabs([
    "🌍 Global Inflation Heatmap",
    "📈 USA vs India CPI",
    "💧 Liquidity Analysis",
    "📊 Correlation Matrix",
    "📄 Raw Data"
])

# ============================================================================
# TAB 1 — GLOBAL HEATMAP
# ============================================================================
with tab_global:
    st.subheader("🌍 Global Inflation Heatmap")

    try:
        heat = df_global.pivot_table(index="Country", columns="Year", values="Inflation")
        fig_heat = px.imshow(
            heat,
            color_continuous_scale="RdYlGn_r",
            labels={"color": "Inflation (%)"},
            aspect="auto"
        )
        fig_heat.update_layout(template="plotly_dark")
        st.plotly_chart(fig_heat, use_container_width=True)
    except Exception as e:
        st.error(f"Heatmap error: {e}")

# ============================================================================
# TAB 2 — CPI COMPARISON
# ============================================================================
with tab_cpi:
    st.subheader("📈 CPI Trend Comparison (USA vs India)")

    try:
        min_len = min(len(df_usa), len(df_india))
        df_merge = pd.DataFrame({
            "Date": df_usa["Date"][:min_len],
            "USA_CPI": df_usa["CPI"][:min_len],
            "India_CPI": df_india["CPI"][:min_len]
        })

        fig_cpi = px.line(
            df_merge,
            x="Date",
            y=["USA_CPI", "India_CPI"],
            markers=True,
            labels={"value": "CPI", "variable": "Country"},
            title="USA vs India CPI"
        )
        fig_cpi.update_layout(template="plotly_dark")
        st.plotly_chart(fig_cpi, use_container_width=True)
    except Exception as e:
        st.error(f"CPI comparison error: {e}")

# ============================================================================
# TAB 3 — LIQUIDITY
# ============================================================================
with tab_liq:
    st.subheader("💧 Liquidity Trends")

    try:
        fig_liq = px.line(
            df_liq,
            x="Date",
            y=["USA_Liquidity", "India_Liquidity"],
            markers=True,
            labels={"value": "Liquidity Index", "variable": "Country"},
            title="USA vs India Liquidity Trends"
        )
        fig_liq.update_layout(template="plotly_dark")
        st.plotly_chart(fig_liq, use_container_width=True)
    except Exception as e:
        st.error(f"Liquidity error: {e}")

# ============================================================================
# TAB 4 — CORRELATION
# ============================================================================
with tab_corr:
    st.subheader("📊 Correlation Matrix")

    try:
        df_corr = pd.DataFrame({
            "USA_CPI": df_usa["CPI"][:min_len],
            "India_CPI": df_india["CPI"][:min_len],
            "USA_Liquidity": df_liq["USA_Liquidity"][:min_len],
            "India_Liquidity": df_liq["India_Liquidity"][:min_len],
        }).dropna()

        fig_corr = px.imshow(
            df_corr.corr(),
            text_auto=True,
            aspect="auto",
            color_continuous_scale="RdBu_r",
            title="CPI ↔ Liquidity Correlations"
        )
        fig_corr.update_layout(template="plotly_dark")
        st.plotly_chart(fig_corr, use_container_width=True)
    except Exception as e:
        st.error(f"Correlation error: {e}")

# ============================================================================
# TAB 5 — RAW DATA
# ============================================================================
with tab_raw:
    st.subheader("📄 Full Dataset Preview")

    st.write("### USA CPI")
    st.dataframe(df_usa)

    st.write("### India CPI")
    st.dataframe(df_india)

    st.write("### Global Inflation")
    st.dataframe(df_global)

    st.write("### Liquidity (USA / India)")
    st.dataframe(df_liq)
