import streamlit as st
import pandas as pd

from src.auth_manager import ensure_logged_in, is_admin
from src.db_manager import run_sql_query, DB_PATH, connect_db
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()


# ---------------------------------------------------------
# AUTH CHECK
# ---------------------------------------------------------
ensure_logged_in()

st.title("🧪 SQL Query Engine (Safe Mode)")
st.caption("Run safe SELECT queries on your database. Admin features enabled for admin accounts.")

# Admin Badge
if is_admin():
    st.success("🛡 Admin Mode Enabled")
else:
    st.info("🔒 Standard Mode — only SELECT queries are allowed.")

# ---------------------------------------------------------
# LAYOUT TOP
# ---------------------------------------------------------
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Write SQL Query")

    sql_query = st.text_area(
        "SQL (SELECT only — all other commands blocked):",
        height=180,
        placeholder="SELECT * FROM usa_cpi LIMIT 10"
    )

with col2:
    st.subheader("Templates")

    template = st.selectbox(
        "Choose Template:",
        [
            "SELECT * FROM usa_cpi LIMIT 10",
            "SELECT * FROM india_cpi LIMIT 10",
            "SELECT * FROM global_inflation LIMIT 10",
            "SELECT * FROM liquidity LIMIT 10",
            "SELECT name FROM sqlite_master WHERE type='table'"
        ]
    )

    if st.button("Load Template"):
        sql_query = template
        st.rerun()

# ---------------------------------------------------------
# RUN QUERY
# ---------------------------------------------------------
st.markdown("---")

if st.button("Run Query", type="primary"):
    if not sql_query.strip():
        st.warning("Write a SQL query first.")
        st.stop()

    df, err = run_sql_query(sql_query)

    if err:
        st.error(err)
        st.stop()

    st.success("Query executed successfully.")
    st.dataframe(df, use_container_width=True)

    # ---------------------------------------------------------
    # EXPORT BLOCK (CSV + EXCEL)
    # ---------------------------------------------------------
    with st.expander("📤 Export Results"):
        colA, colB = st.columns(2)

        # CSV Download
        with colA:
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name="query_results.csv",
                mime="text/csv"
            )

        # Excel Download
        with colB:
            from io import BytesIO
            buffer = BytesIO()
            df.to_excel(buffer, index=False, sheet_name="Results")
            buffer.seek(0)

            st.download_button(
                label="Download Excel",
                data=buffer,
                file_name="query_results.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
