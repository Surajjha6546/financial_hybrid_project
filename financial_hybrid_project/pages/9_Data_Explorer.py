import streamlit as st
import pandas as pd
import plotly.express as px

from src.auth_manager import require_login
from src.db_manager import (
    get_india_cpi_df,
    get_usa_cpi_df,
    get_global_inflation_df,
    get_liquidity_df,
)
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

# ---------------- AUTH ----------------
require_login()

st.title("🧭 Data Explorer & CSV Preview")

st.caption(
    "Explore existing datasets from the finance database, "
    "and optionally upload a CSV for analysis (preview only, DB not modified)."
)

# -------------------------------------------------------------------
# LOAD CORE DATASETS FROM DB
# -------------------------------------------------------------------
india_cpi = get_india_cpi_df().copy()
usa_cpi = get_usa_cpi_df().copy()
global_inf = get_global_inflation_df().copy()
liq = get_liquidity_df().copy()

for df in (india_cpi, usa_cpi, liq):
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df.dropna(subset=["Date"], inplace=True)
    df.sort_values("Date", inplace=True)

# Guard in case something is empty
if india_cpi.empty and usa_cpi.empty and global_inf.empty and liq.empty:
    st.error("All datasets are empty. Check DB seeding.")
    st.stop()

# -------------------------------------------------------------------
# SESSION-LEVEL UPLOADED CSV
# -------------------------------------------------------------------
if "uploaded_df" not in st.session_state:
    st.session_state["uploaded_df"] = None
    st.session_state["uploaded_name"] = None

# -------------------------------------------------------------------
# PAGE TABS
# -------------------------------------------------------------------
tab_explore, tab_upload = st.tabs(["📊 Explore DB Datasets", "📥 Upload & Preview CSV"])

# ===================================================================
# TAB 1 — EXPLORE DB DATASETS
# ===================================================================
with tab_explore:
    st.subheader("📊 Explore Stored Datasets")

    DATASETS = {
        "India CPI": ("india_cpi", india_cpi),
        "USA CPI": ("usa_cpi", usa_cpi),
        "Global Inflation": ("global_inflation", global_inf),
        "Liquidity (India & USA)": ("liquidity", liq),
    }

    # Add uploaded CSV as an optional dataset if present
    if st.session_state["uploaded_df"] is not None:
        DATASETS[f"Uploaded CSV: {st.session_state['uploaded_name']}"] = (
            "uploaded",
            st.session_state["uploaded_df"],
        )

    dataset_label = st.selectbox("Select dataset to explore:", list(DATASETS.keys()))
    dataset_key, df = DATASETS[dataset_label]

    if df is None or df.empty:
        st.warning("Selected dataset is empty.")
        st.stop()

    # ------------- FILTERS DEPENDING ON DATASET TYPE -------------
    if dataset_key in ("india_cpi", "usa_cpi", "liquidity"):
        # Date-based filter
        min_date = df["Date"].min().date()
        max_date = df["Date"].max().date()
        date_range = st.date_input(
            "Filter by date range:",
            (min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        if isinstance(date_range, tuple):
            start, end = date_range
        else:
            start, end = min_date, max_date

        df_f = df[(df["Date"].dt.date >= start) & (df["Date"].dt.date <= end)].copy()
    elif dataset_key == "global_inflation":
        # Year & country filters
        st.write("Use Year and Country filters for global inflation.")

        min_year = int(df["Year"].min())
        max_year = int(df["Year"].max())
        year_range = st.slider(
            "Year range:",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year),
            step=1,
        )

        all_countries = sorted(df["Country"].unique())
        selected_countries = st.multiselect(
            "Countries:",
            all_countries,
            default=all_countries,
        )

        df_f = df[
            (df["Year"] >= year_range[0])
            & (df["Year"] <= year_range[1])
            & (df["Country"].isin(selected_countries))
        ].copy()
    else:
        # Uploaded CSV — allow no filter by default, but try date if present
        df_f = df.copy()
        if "Date" in df_f.columns:
            df_f["Date"] = pd.to_datetime(df_f["Date"], errors="ignore")

    if df_f.empty:
        st.warning("No data for selected filters.")
        st.stop()

    st.markdown("---")

    # ------------- QUICK PLOT CONTROLS -------------
    st.subheader("📈 Quick Visual")

    if dataset_key in ("india_cpi", "usa_cpi"):
        metric = st.selectbox(
            "Metric:",
            [c for c in ["CPI", "Food", "Fuel", "Core"] if c in df_f.columns],
        )
        fig = px.line(
            df_f,
            x="Date",
            y=metric,
            title=f"{dataset_label} — {metric}",
            markers=True,
            template="plotly_dark",
        )
        st.plotly_chart(fig, use_container_width=True)

    elif dataset_key == "global_inflation":
        fig = px.line(
            df_f,
            x="Year",
            y="Inflation",
            color="Country",
            title="Global Inflation – by Country",
            markers=True,
            template="plotly_dark",
        )
        st.plotly_chart(fig, use_container_width=True)

    elif dataset_key == "liquidity":
        # allow user to pick series
        series = st.radio(
            "Series:",
            ["India_Liquidity", "USA_Liquidity"],
            horizontal=True,
        )
        fig = px.line(
            df_f,
            x="Date",
            y=series,
            title=f"Liquidity — {series.replace('_', ' ')}",
            markers=True,
            template="plotly_dark",
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        # generic plot for uploaded CSV if numeric columns exist
        num_cols = df_f.select_dtypes(include="number").columns.tolist()
        if num_cols:
            x_col = st.selectbox("X axis:", df_f.columns, index=0)
            y_col = st.selectbox("Y axis:", num_cols, index=0)
            fig = px.line(
                df_f.sort_values(x_col),
                x=x_col,
                y=y_col,
                title=f"Quick Plot – {y_col} vs {x_col}",
                markers=True,
                template="plotly_dark",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Uploaded CSV has no numeric columns to plot.")

    st.markdown("---")

    # ------------- SUMMARY + RAW TABLE -------------
    st.subheader("📊 Summary Statistics")
    with st.expander("Show summary statistics"):
        st.dataframe(df_f.describe(include="all").T)

    st.subheader("📄 Raw Data")
    st.dataframe(df_f, use_container_width=True)

# ===================================================================
# TAB 2 — CSV UPLOAD & PREVIEW
# ===================================================================
with tab_upload:
    st.subheader("📥 Upload CSV (Preview Only)")

    st.caption(
        "Upload a CSV to preview and analyze it in this session. "
        "This does **not** modify the database; it is for analysis only."
    )

    uploaded = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded is not None:
        try:
            df_up = pd.read_csv(uploaded)
        except Exception:
            try:
                df_up = pd.read_csv(uploaded, sep=";")
            except Exception as e:
                st.error(f"Failed to read CSV: {e}")
                df_up = None

        if df_up is not None:
            st.session_state["uploaded_df"] = df_up
            st.session_state["uploaded_name"] = uploaded.name

            st.success(f"Loaded: {uploaded.name}  —  {df_up.shape[0]} rows, {df_up.shape[1]} columns")

            st.subheader("🔎 Preview")
            st.dataframe(df_up.head(100), use_container_width=True)

            st.subheader("📊 Column Info")
            info = pd.DataFrame(
                {
                    "Column": df_up.columns,
                    "Non-Null Count": df_up.notna().sum().values,
                    "Dtype": [str(t) for t in df_up.dtypes.values],
                }
            )
            st.dataframe(info)

            num_cols = df_up.select_dtypes(include="number").columns.tolist()
            if num_cols:
                st.subheader("⚡ Quick Chart (Uploaded CSV)")
                x_col = st.selectbox("X axis (uploaded):", df_up.columns, index=0, key="up_x")
                y_col = st.selectbox("Y axis (uploaded):", num_cols, index=0, key="up_y")

                fig_u = px.line(
                    df_up.sort_values(x_col),
                    x=x_col,
                    y=y_col,
                    title=f"{y_col} vs {x_col} (Uploaded)",
                    markers=True,
                    template="plotly_dark",
                )
                st.plotly_chart(fig_u, use_container_width=True)

            st.info(
                "If you want this upload to also be written into the database later, "
                "we can wire that in a separate admin-only tool. For now it's analysis-only."
            )
    else:
        if st.session_state["uploaded_df"] is not None:
            st.info(
                f"Using previously uploaded CSV: {st.session_state['uploaded_name']} "
                "(available in Explore tab)."
            )
        else:
            st.info("No CSV uploaded yet.")
