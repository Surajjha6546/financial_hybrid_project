import streamlit as st
import plotly.express as px
import pandas as pd

from src.auth_manager import ensure_logged_in
from src.ai_risk_model import predict_ml_risk_score, get_feature_importance
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

# ------------------------------
# AUTH
# ------------------------------
ensure_logged_in()

st.title("🤖 AI Risk Lab — ML-based Risk Scoring")

st.write(
    """
    This lab uses a **Random Forest ML model** trained on synthetic macro data  
    to produce an AI-driven risk score based on your inputs.
    """
)

# ------------------------------
# INPUT SLIDERS
# ------------------------------
st.subheader("🎛 Input Risk Factors (0–100)")

col1, col2 = st.columns(2)
with col1:
    cpi = st.slider("Inflation / CPI Risk", 0, 100, 60)
    liq = st.slider("Liquidity Tightness", 0, 100, 55)
with col2:
    vol = st.slider("Market Volatility", 0, 100, 50)
    rate = st.slider("Interest Rate Pressure", 0, 100, 45)

# ------------------------------
# CLASSIC VS AI COMPARISON
# ------------------------------
st.subheader("⚖️ Risk Score Comparison")

# Classic weighted risk (your old logic mirrored here)
classic_score = 0.4 * cpi + 0.3 * liq + 0.2 * vol + 0.1 * rate
ml_score = predict_ml_risk_score(cpi, liq, vol, rate)

col_a, col_b = st.columns(2)
with col_a:
    st.metric("Classic Risk Score", f"{classic_score:.2f}")
with col_b:
    st.metric("🤖 AI Risk Score (RandomForest)", f"{ml_score:.2f}")

# ------------------------------
# FEATURE IMPORTANCE
# ------------------------------
st.subheader("📊 Feature Importance (AI Model View)")

fi = get_feature_importance()
fi_df = pd.DataFrame(
    {"Factor": list(fi.keys()), "Importance": list(fi.values())}
).sort_values("Importance", ascending=False)

fig_fi = px.bar(
    fi_df,
    x="Factor",
    y="Importance",
    title="AI Model Feature Importance",
)
st.plotly_chart(fig_fi, use_container_width=True)

# ------------------------------
# NOTES
# ------------------------------
with st.expander("ℹ How this AI model works"):
    st.write(
        """
        - The model is a **RandomForestRegressor** trained on synthetic macro scenarios.  
        - It learns a non-linear mapping from 4 factors → risk score.  
        - This is a **v2 AI enhancement** over the linear weighted formula.  
        - You can later swap in a model trained on real world data without changing this UI.
        """
    )
