import streamlit as st

from src.auth_manager import is_logged_in, logout_user
from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_global_inflation_df,
    get_liquidity_df,
)
from src.ui_theme import inject_global_css, kpi_card

# -------------------------------------------------
# PAGE CONFIG (ONLY HERE, NOWHERE ELSE)
# -------------------------------------------------
st.set_page_config(
    page_title="Financial Intelligence Suite",
    page_icon="📊",
    layout="wide",
)

# Inject global CSS theme
inject_global_css()

# -------------------------------------------------
# TOP BAR: TITLE + LOGIN STATUS
# -------------------------------------------------
col_logo, col_user = st.columns([4, 1])

with col_logo:
    st.markdown(
        """
        <div class="hero-card">
            <h1>🏛️ Financial Intelligence Suite</h1>
            <p style="margin-top: 4px; color:#9ca3af; font-size:0.95rem;">
                Unified analytics for CPI, liquidity, inflation, risk and forecasting — 
                designed for banking & macro research environments.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_user:
    st.write("")  # spacing
    if is_logged_in():
        st.success(f"Logged in as: {st.session_state.get('username', 'user')}")
        if st.button("Logout"):
            logout_user()
    else:
        st.info("Not logged in\nGo to **Login** page")


st.markdown("")

# -------------------------------------------------
# QUICK KPIs (read-only, from DB)
# -------------------------------------------------
usa = get_usa_cpi_df()
india = get_india_cpi_df()
glob = get_global_inflation_df()
liq = get_liquidity_df()

col1, col2, col3, col4 = st.columns(4)

with col1:
    if not usa.empty:
        latest = usa.sort_values("Date").iloc[-1]
        kpi_card(
            "USA CPI (Latest)",
            f"{latest['CPI']:.1f}",
            f"as of {latest['Date']}",
        )
    else:
        kpi_card("USA CPI (Latest)", "—", "No data")

with col2:
    if not india.empty:
        latest_i = india.sort_values("Date").iloc[-1]
        kpi_card(
            "India CPI (Latest)",
            f"{latest_i['CPI']:.1f}",
            f"as of {latest_i['Date']}",
        )
    else:
        kpi_card("India CPI (Latest)", "—", "No data")

with col3:
    if not glob.empty:
        last_row = glob.sort_values("Year").iloc[-1]
        kpi_card(
            "Global Inflation",
            f"{last_row['Inflation']:.1f}%",
            f"{last_row['Country']} • {int(last_row['Year'])}",
        )
    else:
        kpi_card("Global Inflation", "—", "No data")

with col4:
    if not liq.empty:
        last_liq = liq.sort_values("Date").iloc[-1]
        kpi_card(
            "Liquidity (USA / India)",
            f"{last_liq['USA_Liquidity']:.0f} / {last_liq['India_Liquidity']:.0f}",
            f"as of {last_liq['Date']}",
        )
    else:
        kpi_card("Liquidity (USA / India)", "—", "No data")

st.markdown("---")

# -------------------------------------------------
# FEATURE GRID (NAV OVERVIEW)
# -------------------------------------------------
st.markdown("### 🔭 Explore Modules from the Sidebar")

colA, colB, colC = st.columns(3)

with colA:
    st.markdown(
        """
        <div class="feature-card">
            <h4>📈 CPI Dashboards</h4>
            <p style="color:#9ca3af; font-size:0.9rem;">
                • USA CPI (offline + live)<br>
                • India CPI with Food / Fuel / Core<br>
                • YoY views, trend lines and filters
            </p>
            <p style="font-size:0.8rem; color:#6b7280;">Use pages: <b>1_USA_CPI</b>, <b>2_India_CPI</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with colB:
    st.markdown(
        """
        <div class="feature-card">
            <h4>🌍 Global & Liquidity Analytics</h4>
            <p style="color:#9ca3af; font-size:0.9rem;">
                • Global inflation heatmaps & trends<br>
                • USA / India liquidity tracks<br>
                • Combined Analytics overview
            </p>
            <p style="font-size:0.8rem; color:#6b7280;">Use pages: <b>3_Global_Inflation</b>, <b>4_Liquidity</b>, <b>5_Combined_Analytics</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with colC:
    st.markdown(
        """
        <div class="feature-card">
            <h4>🧠 Risk • Forecast • SQL • Reports</h4>
            <p style="color:#9ca3af; font-size:0.9rem;">
                • Risk Analysis & Risk Meter<br>
                • Forecast Studio (ARIMA / Regression)<br>
                • SQL Engine, Snapshots, PDF & Excel reports
            </p>
            <p style="font-size:0.8rem; color:#6b7280;">
                Use pages: <b>6_Risk_Analysis</b>, <b>7_Risk_Meter</b>, 
                <b>8_Forecasting</b>, <b>9_Data_Explorer</b>, 
                <b>10_Query_Engine</b>, <b>11_Snapshot_Manager</b>, <b>12_Reports</b>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

st.markdown(
    """
    <p style="color:#6b7280; font-size:0.8rem; margin-top:12px;">
    Tip: Use the left sidebar to switch between modules. 
    Live/Offline toggles and upload tools are inside each individual page.
    </p>
    """,
    unsafe_allow_html=True,
)
