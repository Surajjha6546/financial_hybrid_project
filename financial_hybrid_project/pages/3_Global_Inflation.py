import streamlit as st
import pandas as pd
import plotly.express as px

from src.db_manager import get_global_inflation_df
from src.live_data_manager import get_global_inflation_live_smart
from src.ui_theme import inject_global_css, kpi_card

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

# --------------------------------------------------------
# HEADER
# --------------------------------------------------------
st.title("🌍 Global Inflation Dashboard")

# --------------------------------------------------------
# MODE SELECTION
# --------------------------------------------------------
mode = st.radio(
    "Select Mode",
    ["Offline (Database)", "Online (Live API)"],
    horizontal=True
)

# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------
if mode.startswith("Offline"):
    df = get_global_inflation_df().copy()
else:
    df_live = get_global_inflation_live_smart()
    if df_live is None or len(df_live) == 0:
        st.warning("⚠ Live API unavailable — using offline database.")
        df = get_global_inflation_df().copy()
    else:
        st.success("🟢 Loaded Global Inflation from Live Source.")
        df = df_live.copy()

# Validate
required = ["Year", "Country", "Inflation"]
if not isinstance(df, pd.DataFrame) or any(col not in df.columns for col in required):
    st.error("❌ Invalid global inflation dataset.")
    st.stop()

# Clean data
df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
df = df.dropna(subset=["Year"]).sort_values(["Country", "Year"]).reset_index(drop=True)

# --------------------------------------------------------
# FILTER SECTION
# --------------------------------------------------------
st.subheader("🔍 Filters")

row1 = st.container()
row2 = st.container()

with row1:
    countries = st.multiselect(
        "Select Countries",
        sorted(df["Country"].unique()),
        default=sorted(df["Country"].unique())
    )

with row2:
    yr_min, yr_max = int(df["Year"].min()), int(df["Year"].max())
    year_range = st.slider(
        "Year Range",
        min_value=yr_min, max_value=yr_max,
        value=(yr_min, yr_max)
    )

# Apply filters
df_filtered = df[
    (df["Country"].isin(countries)) &
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1])
].copy()

# --------------------------------------------------------
# YoY CALCULATION
# --------------------------------------------------------
df_yoy = df_filtered.copy()
df_yoy["YoY"] = (
    df_yoy.sort_values(["Country", "Year"])
          .groupby("Country")["Inflation"]
          .diff()
)

df_yoy = df_yoy.dropna(subset=["YoY"])

# --------------------------------------------------------
# TABS UI
# --------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📈 Inflation Trend", "📊 YoY Change", "🔥 Heatmap"])

# --------------------------------------------------------
# TAB 1 — Inflation Trend
# --------------------------------------------------------
with tab1:
    st.subheader("📈 Inflation Trend Over Time")

    fig_trend = px.line(
        df_filtered,
        x="Year",
        y="Inflation",
        color="Country",
        markers=True,
        title="Inflation Trend",
    )
    fig_trend.update_traces(connectgaps=False)
    fig_trend.update_layout(height=450, template="plotly_dark")

    st.plotly_chart(fig_trend, use_container_width=True)


# --------------------------------------------------------
# TAB 2 — YoY Change
# --------------------------------------------------------
with tab2:
    st.subheader("📊 YoY Inflation Change (Difference)")

    fig_yoy = px.line(
        df_yoy,
        x="Year",
        y="YoY",
        color="Country",
        markers=True,
        title="YoY Inflation Change",
    )
    fig_yoy.update_traces(connectgaps=False)
    fig_yoy.update_layout(height=450, template="plotly_dark")

    st.plotly_chart(fig_yoy, use_container_width=True)


# --------------------------------------------------------
# TAB 3 — HEATMAP
# --------------------------------------------------------
with tab3:
    st.subheader("🔥 Global Inflation Heatmap")

    pivot = df_filtered.pivot(index="Country", columns="Year", values="Inflation")

    fig_heat = px.imshow(
        pivot,
        text_auto=True,
        color_continuous_scale="Inferno",
        aspect="auto",
        title="Inflation Heatmap"
    )
    fig_heat.update_layout(height=500, template="plotly_dark")

    st.plotly_chart(fig_heat, use_container_width=True)
