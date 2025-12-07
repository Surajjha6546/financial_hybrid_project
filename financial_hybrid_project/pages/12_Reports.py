import streamlit as st
import pandas as pd
from datetime import datetime

from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_global_inflation_df,
    get_liquidity_df
)

from src.reporting import (
    generate_pdf_report,
    generate_excel_report
)
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

st.title("📑 Custom Report Builder")

st.markdown("""
Create professional PDF or Excel reports  
based on USA CPI, India CPI, Global Inflation, or Liquidity Data.
""")

# -------------------------------------
# 1) SELECT DATASET
# -------------------------------------

dataset = st.selectbox(
    "Choose dataset",
    [
        "USA CPI",
        "India CPI",
        "Global Inflation",
        "Liquidity"
    ]
)

# Load selected dataset
if dataset == "USA CPI":
    df = get_usa_cpi_df().copy()

elif dataset == "India CPI":
    df = get_india_cpi_df().copy()

elif dataset == "Global Inflation":
    df = get_global_inflation_df().copy()

elif dataset == "Liquidity":
    df = get_liquidity_df().copy()

else:
    df = pd.DataFrame()

if df.empty:
    st.error("Dataset is empty or failed to load.")
    st.stop()

# Ensure date column exists
date_col = None
for c in df.columns:
    if "date" in c.lower():
        date_col = c
        break

if date_col:
    df[date_col] = pd.to_datetime(df[date_col])
else:
    # for Global Inflation (Year-based)
    date_col = None

# -------------------------------------
# 2) SETTINGS PANEL
# -------------------------------------

with st.expander("⚙️ Report Settings", expanded=True):

    # Date range selection only if date exists
    if date_col:
        min_date = df[date_col].min()
        max_date = df[date_col].max()

        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date)
        )

        # Apply date filter
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = date_range
            df = df[(df[date_col] >= pd.to_datetime(start)) &
                    (df[date_col] <= pd.to_datetime(end))]

    # Column selector
    selected_cols = st.multiselect(
        "Select columns to include in report",
        df.columns.tolist(),
        default=df.columns.tolist()
    )

    df_filtered = df[selected_cols].copy()

    # Toggles
    include_stats = st.checkbox("Include Statistical Summary", True)
    include_charts = st.checkbox("Include Charts", True)
    include_yoy = st.checkbox("Include YoY Change (if applicable)", True)

# -------------------------------------
# 3) PREVIEW
# -------------------------------------

st.subheader("🔍 Preview")
st.dataframe(df_filtered, use_container_width=True)

# -------------------------------------
# 4) GENERATE REPORT SECTION
# -------------------------------------

st.markdown("---")
st.subheader("📤 Export Report")

col_pdf, col_excel = st.columns(2)

with col_pdf:
    if st.button("📄 Download PDF Report"):
        pdf_bytes = generate_pdf_report(
            df_filtered,
            title=f"{dataset} Report",
            include_stats=include_stats,
            include_charts=include_charts,
            include_yoy=include_yoy,
        )

        st.download_button(
            label="Download PDF",
            data=pdf_bytes,
            file_name=f"{dataset}_Report.pdf",
            mime="application/pdf"
        )

with col_excel:
    if st.button("📊 Download Excel Report"):
        excel_bytes = generate_excel_report(df_filtered)

        st.download_button(
            label="Download Excel",
            data=excel_bytes,
            file_name=f"{dataset}_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
