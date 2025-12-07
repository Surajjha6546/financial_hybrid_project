import streamlit as st

def inject_global_css():
    """Inject global CSS for premium look."""
    st.markdown(
        """
        <style>
        /* Global Background & Font */
        body {
            background-color: #050816;
        }
        .main {
            background: radial-gradient(circle at top, #111827 0, #020617 55%);
            color: #e5e7eb;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #020617 0%, #020617 60%, #111827 100%);
            border-right: 1px solid #1f2937;
        }
        [data-testid="stSidebar"] * {
            color: #e5e7eb !important;
        }

        /* Headers */
        h1, h2, h3, h4 {
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            letter-spacing: 0.03em;
        }

        /* Top hero container */
        .hero-card {
            border-radius: 18px;
            padding: 18px 22px;
            background: linear-gradient(135deg, rgba(56,189,248,0.12), rgba(129,140,248,0.10));
            border: 1px solid rgba(148,163,184,0.35);
            box-shadow: 0 18px 40px rgba(15,23,42,0.7);
        }

        /* KPI cards */
        .kpi-card {
            border-radius: 16px;
            padding: 14px 18px;
            background: radial-gradient(circle at top, #111827 0, #020617 65%);
            border: 1px solid rgba(31,41,55,0.9);
            box-shadow: 0 10px 25px rgba(15,23,42,0.85);
        }
        .kpi-title {
            font-size: 0.80rem;
            text-transform: uppercase;
            letter-spacing: 0.14em;
            color: #9ca3af;
        }
        .kpi-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: #e5e7eb;
        }
        .kpi-sub {
            font-size: 0.82rem;
            color: #9ca3af;
        }

        /* Feature tiles */
        .feature-card {
            border-radius: 16px;
            padding: 14px 16px;
            background: rgba(15,23,42,0.9);
            border: 1px solid rgba(55,65,81,0.9);
            transition: all 0.2s ease-out;
        }
        .feature-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 30px rgba(15,23,42,0.9);
            border-color: rgba(129,140,248,0.9);
        }

        /* Buttons */
        button[kind="primary"] {
            border-radius: 999px !important;
        }
        .stDownloadButton button, .stButton button {
            border-radius: 999px !important;
            border: 1px solid rgba(148,163,184,0.5);
        }

        /* Metrics */
        [data-testid="stMetricValue"] {
            font-size: 1.3rem;
        }

        /* Smaller radio/label text */
        .stRadio label {
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(title: str, value: str, subtitle: str):
    """Render a small KPI card."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
