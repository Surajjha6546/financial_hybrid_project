import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.db_manager import get_india_cpi_df
from src.live_data_manager import get_india_cpi_live_smart
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()


# ------------------------------
# TITLE
# ------------------------------
st.title("India CPI Analytics")

# ------------------------------
# DATA SOURCE SELECTOR
# ------------------------------
source = st.radio(
    "Select data source:",
    ["Offline (Database)", "Online (Live API)"],
    horizontal=True
)

# ------------------------------
# AUTH CHECK
# ------------------------------
from src.auth_manager import ensure_logged_in
ensure_logged_in()


# ============================================================================
# 1) LOAD DATA (SAFE)
# ============================================================================
if source.startswith("Offline"):
    df = get_india_cpi_df().copy()
else:
    df_live = get_india_cpi_live_smart()
    if df_live is None or len(df_live) == 0:
        st.warning("⚠ Live API unavailable — using offline database.")
        df = get_india_cpi_df().copy()
    else:
        df = df_live.copy()

if not isinstance(df, pd.DataFrame) or df.empty:
    st.error("❌ India CPI dataset invalid.")
    st.stop()

# Ensure required columns (avoid KeyError)
required_cols = ["Date", "CPI", "Food", "Fuel", "Core"]
for c in required_cols:
    if c not in df.columns:
        df[c] = None

df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)

# ============================================================================
# 2) YoY CALCULATION
# ============================================================================
if df["Date"].dt.to_period("M").is_unique:
    df["YoY"] = df["CPI"].pct_change() * 100
else:
    df["YoY"] = df["CPI"].pct_change(12) * 100


# ============================================================================
# 3) KPI ROW
# ============================================================================
col1, col2, col3 = st.columns(3)

latest = df.iloc[-1]
prev = df.iloc[-2]

col1.metric("Latest CPI", f"{latest['CPI']:.2f}")
col2.metric("YoY Inflation", f"{latest['YoY']:.2f}%")

trend = "⬆️ Rising" if latest["CPI"] > prev["CPI"] else "⬇️ Falling"
col3.metric("Trend", trend)


# ============================================================================
# 4) TABS LAYOUT (Same style as USA Page)
# ============================================================================
tab_trend, tab_yoy, tab_components, tab_trendline, tab_raw = st.tabs(
    ["📊 CPI Trend", "📈 YoY Inflation", "🧩 Components", "📉 Trendline", "📄 Raw Data"]
)


# ------------------------------
# TAB 1 — CPI Trend
# ------------------------------
with tab_trend:
    st.subheader("📊 CPI Trend (India)")

    fig = px.line(df, x="Date", y="CPI", markers=True, title="India CPI Over Time")
    fig.update_layout(template="plotly_dark", height=450)

    st.plotly_chart(fig, use_container_width=True)


# ------------------------------
# TAB 2 — YoY Inflation
# ------------------------------
with tab_yoy:
    st.subheader("📈 YoY Inflation (%)")

    fig_yoy = px.bar(
        df,
        x="Date",
        y="YoY",
        title="YoY Inflation (%)",
        color="YoY",
        color_continuous_scale="RdYlGn_r"
    )
    fig_yoy.update_layout(template="plotly_dark", height=450)

    st.plotly_chart(fig_yoy, use_container_width=True)


# ------------------------------
# TAB 3 — Components Trend
# ------------------------------
with tab_components:
    st.subheader("🧩 CPI Components Trend")

    options = {
        "Headline CPI": "CPI",
        "Food Inflation": "Food",
        "Fuel Inflation": "Fuel",
        "Core Inflation": "Core",
    }

    selected_labels = st.multiselect(
        "Select Indicators:",
        options=list(options.keys()),
        default=["Headline CPI"]
    )

    selected_cols = [options[x] for x in selected_labels]

    df_plot = df[["Date"] + selected_cols].copy()

    fig_comp = px.line(df_plot, x="Date", y=selected_cols, markers=True)
    fig_comp.update_layout(template="plotly_dark", height=450)

    st.plotly_chart(fig_comp, use_container_width=True)


# ------------------------------
# TAB 4 — Trendline (OLS)
# ------------------------------
with tab_trendline:
    st.subheader("📉 Trendline — CPI (India)")

    fig3 = px.scatter(df, x="Date", y="CPI", trendline="ols")
    fig3.update_layout(template="plotly_dark", height=450)

    st.plotly_chart(fig3, use_container_width=True)


# ------------------------------
# TAB 5 — Raw Data
# ------------------------------
with tab_raw:
    st.subheader("📄 Raw Data Table")
    st.dataframe(df)
