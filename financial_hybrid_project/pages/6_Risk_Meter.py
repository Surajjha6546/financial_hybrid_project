import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

from src.auth_manager import require_login
from src.db_manager import get_india_cpi_df, get_usa_cpi_df, get_liquidity_df
from src.risk_model import compute_risk_score
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()


# ---------------- AUTH GUARD ----------------
require_login()

st.title("⚠️ Risk Meter – Country Scenario Simulator")

# ---------------- LOAD DATA ----------------
df_india = get_india_cpi_df().copy()
df_usa = get_usa_cpi_df().copy()
df_liq = get_liquidity_df().copy()

for df in (df_india, df_usa, df_liq):
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df.dropna(subset=["Date"], inplace=True)
    df.sort_values("Date", inplace=True)

if df_india.empty or df_usa.empty or df_liq.empty:
    st.error("One or more datasets are empty. Check your database seeding.")
    st.stop()

# ---------------- COUNTRY SELECTOR ----------------
st.subheader("🌍 Select Country Context")

country = st.radio("Country:", ["India", "USA"], horizontal=True)

if country == "India":
    df_country = df_india.merge(
        df_liq[["Date", "India_Liquidity"]],
        on="Date",
        how="inner",
    )
    liq_col = "India_Liquidity"
else:
    df_country = df_usa.merge(
        df_liq[["Date", "USA_Liquidity"]],
        on="Date",
        how="inner",
    )
    liq_col = "USA_Liquidity"

if df_country.empty:
    st.error("No overlapping CPI + Liquidity data for this country.")
    st.stop()

# ---------------- DEFAULT BASE VALUES FROM DB ----------------
latest_row = df_country.iloc[-1]
cpi_raw = float(latest_row["CPI"])
liq_raw = float(latest_row[liq_col])

if len(df_country) >= 2:
    prev_row = df_country.iloc[-2]
    vol_raw = abs(float(latest_row["CPI"]) - float(prev_row["CPI"]))
else:
    vol_raw = 0.0

# Very simple mapping: higher CPI ⇒ higher rate pressure
rate_raw = cpi_raw * 0.7

# Clamp into 0–100 band for the sliders
base_cpi = float(np.clip(cpi_raw, 0, 100))
base_liq = float(np.clip(liq_raw, 0, 100))
base_vol = float(np.clip(vol_raw * 10, 0, 100))   # scaled
base_rate = float(np.clip(rate_raw, 0, 100))

# ---------------- KPI CARDS ----------------
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{country} CPI (latest)", f"{cpi_raw:.2f}")
c2.metric(f"{country} Liquidity (latest)", f"{liq_raw:.2f}")
c3.metric("Volatility proxy", f"{vol_raw:.3f}")
c4.metric("Rate pressure proxy", f"{rate_raw:.2f}")

st.caption("Defaults below are auto-loaded from the latest DB values for the selected country.")
st.markdown("---")

# ---------------- RISK INPUTS + WEIGHTS ----------------
st.subheader("🎛 Configure Current Scenario")

col_left, col_right = st.columns(2)

with col_left:
    cpi = st.slider(
        "CPI / Inflation Risk (0–100)",
        0, 100, int(round(base_cpi)), 1,
        help="Higher CPI = higher inflation risk."
    )
    liq = st.slider(
        "Liquidity Tightness (0–100)",
        0, 100, int(round(base_liq)), 1,
        help="Higher = tighter / worse liquidity conditions."
    )

with col_right:
    vol = st.slider(
        "Volatility Risk (0–100)",
        0, 100, int(round(base_vol)), 1,
        help="Higher = more unstable markets."
    )
    rate = st.slider(
        "Interest Rate Pressure (0–100)",
        0, 100, int(round(base_rate)), 1,
        help="Higher = more rate hike pressure."
    )

st.markdown("#### 🔩 Weights (Relative Importance)")
w1, w2, w3, w4 = st.columns(4)

with w1:
    w_cpi = st.slider("Weight: CPI", 0.0, 1.0, 0.4, 0.05)
with w2:
    w_liq = st.slider("Weight: Liquidity", 0.0, 1.0, 0.3, 0.05)
with w3:
    w_vol = st.slider("Weight: Volatility", 0.0, 1.0, 0.2, 0.05)
with w4:
    w_rate = st.slider("Weight: Rates", 0.0, 1.0, 0.1, 0.05)

score = compute_risk_score(cpi, liq, vol, rate, w_cpi, w_liq, w_vol, w_rate)

# Simple classification
if score < 40:
    risk_label = "LOW"
    msg = "Systemic risk is relatively low."
    box = st.success
elif score < 70:
    risk_label = "MODERATE"
    msg = "Systemic risk is moderate. Conditions should be monitored."
    box = st.warning
else:
    risk_label = "HIGH"
    msg = "Systemic risk is elevated. Stress scenarios likely."
    box = st.error

# ---------------- TABS ----------------
tab_main, tab_scenarios, tab_breakdown = st.tabs(
    ["🎯 Current Gauge", "📈 Scenarios", "🧩 Breakdown"]
)

# =====================================================
# TAB 1 — MAIN GAUGE
# =====================================================
with tab_main:
    st.subheader("🎯 Current Systemic Risk")

    colM1, colM2 = st.columns([2, 1])

    with colM1:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": f"{country} Composite Risk"},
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

    with colM2:
        st.metric("Final Risk Score", f"{score:.2f}", help="Weighted combination of CPI, Liquidity, Volatility, and Rate pressure.")
        box(f"{risk_label} RISK – {msg}")

        st.write("**Inputs used:**")
        st.write(f"- CPI risk: `{cpi}`")
        st.write(f"- Liquidity risk: `{liq}`")
        st.write(f"- Volatility risk: `{vol}`")
        st.write(f"- Rate pressure: `{rate}`")

        st.write("**Weights:**")
        st.write(f"- w_CPI = `{w_cpi:.2f}`")
        st.write(f"- w_Liquidity = `{w_liq:.2f}`")
        st.write(f"- w_Volatility = `{w_vol:.2f}`")
        st.write(f"- w_Rates = `{w_rate:.2f}`")


# =====================================================
# TAB 2 — SCENARIOS
# =====================================================
with tab_scenarios:
    st.subheader("📈 Scenario Simulation")

    st.caption("Base scenario uses DB-derived defaults. Scenarios apply shocks to those defaults.")

    base_score = compute_risk_score(
        base_cpi, base_liq, base_vol, base_rate,
        w_cpi, w_liq, w_vol, w_rate
    )

    scenario = st.radio(
        "Select scenario:",
        [
            "Baseline (DB-derived)",
            "Inflation Shock",
            "Liquidity Crisis",
            "Volatility Spike",
            "Rate Hike Cycle",
        ],
        horizontal=False,
    )

    sc_cpi, sc_liq, sc_vol, sc_rate = base_cpi, base_liq, base_vol, base_rate

    if scenario == "Inflation Shock":
        sc_cpi = np.clip(base_cpi + 25, 0, 100)
        sc_rate = np.clip(base_rate + 20, 0, 100)
    elif scenario == "Liquidity Crisis":
        sc_liq = np.clip(base_liq + 30, 0, 100)
        sc_vol = np.clip(base_vol + 15, 0, 100)
    elif scenario == "Volatility Spike":
        sc_vol = np.clip(base_vol + 30, 0, 100)
    elif scenario == "Rate Hike Cycle":
        sc_rate = np.clip(base_rate + 30, 0, 100)
        sc_cpi = np.clip(base_cpi - 10, 0, 100)

    scenario_score = compute_risk_score(
        sc_cpi, sc_liq, sc_vol, sc_rate,
        w_cpi, w_liq, w_vol, w_rate
    )

    colS1, colS2 = st.columns(2)

    with colS1:
        st.markdown("##### Baseline vs Scenario Score")
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(name="Baseline", x=["Risk Score"], y=[base_score]))
        fig_comp.add_trace(go.Bar(name=scenario, x=["Risk Score"], y=[scenario_score]))
        fig_comp.update_layout(barmode="group", template="plotly_dark")
        st.plotly_chart(fig_comp, use_container_width=True)

    with colS2:
        delta = scenario_score - base_score
        st.metric(
            label=f"{scenario} – Risk Delta",
            value=f"{scenario_score:.2f}",
            delta=f"{delta:+.2f}",
        )

        st.write("**Scenario factors:**")
        st.write(f"- CPI risk → `{sc_cpi:.1f}`")
        st.write(f"- Liquidity risk → `{sc_liq:.1f}`")
        st.write(f"- Volatility risk → `{sc_vol:.1f}`")
        st.write(f"- Rate pressure → `{sc_rate:.1f}`")


# =====================================================
# TAB 3 — BREAKDOWN
# =====================================================
with tab_breakdown:
    st.subheader("🧩 Risk Component Breakdown (Current Inputs)")

    comp_values = {
        "CPI / Inflation": cpi * w_cpi,
        "Liquidity": liq * w_liq,
        "Volatility": vol * w_vol,
        "Rates": rate * w_rate,
    }

    df_comp = pd.DataFrame(
        {"Component": list(comp_values.keys()), "Weighted_Score": list(comp_values.values())}
    )

    fig_bar = px.bar(
        df_comp,
        x="Component",
        y="Weighted_Score",
        title="Contribution to Final Risk Score",
        color="Weighted_Score",
        color_continuous_scale="RdYlGn_r",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("📌 Raw Values")
    st.write("**Raw scores (0–100 scale):**")
    st.write(
        pd.DataFrame(
            {
                "Metric": ["CPI", "Liquidity", "Volatility", "Rates"],
                "Value": [cpi, liq, vol, rate],
            }
        )
    )

st.success("✅ Risk Meter loaded successfully.")
