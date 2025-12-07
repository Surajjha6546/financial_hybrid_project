import pandas as pd
import numpy as np
from src.db_manager import (
    get_usa_cpi_df,
    get_india_cpi_df,
    get_global_inflation_df,
    get_liquidity_df,
)

# ============================================================
# LOAD ALL DATASETS
# ============================================================
def load_all():
    data = {
        "usa": get_usa_cpi_df().copy(),
        "india": get_india_cpi_df().copy(),
        "global": get_global_inflation_df().copy(),
        "liquidity": get_liquidity_df().copy()
    }

    # clean
    for k in data:
        if "Date" in data[k].columns:
            data[k]["Date"] = pd.to_datetime(data[k]["Date"], errors="coerce")
            data[k] = data[k].dropna().sort_values("Date")

    return data


# ============================================================
# SIMPLE NLP PARSER
# ============================================================
def parse_intent(query: str):
    q = query.lower()

    if "compare" in q and "cpi" in q:
        return "compare_cpi"

    if "yoy" in q:
        return "yoy"

    if "liquidity" in q:
        return "liquidity_trend"

    if "inflation" in q or "global" in q:
        return "global_inflation"

    if "correlation" in q:
        return "correlation"

    return "unknown"


# ============================================================
# AGENT ACTIONS
# ============================================================
def handle_compare_cpi(data):
    usa = data["usa"]
    ind = data["india"]

    merged = pd.DataFrame({
        "Date": usa["Date"].reset_index(drop=True),
        "USA_CPI": usa["CPI"].reset_index(drop=True),
        "India_CPI": ind["CPI"].reset_index(drop=True)
    })

    last_usa = merged["USA_CPI"].iloc[-1]
    last_ind = merged["India_CPI"].iloc[-1]

    diff = last_ind - last_usa

    return {
        "type": "text",
        "content": f"""
USA CPI (latest): **{last_usa:.2f}**  
India CPI (latest): **{last_ind:.2f}**  

India is **{diff:+.2f} points** {'higher' if diff>0 else 'lower'} than USA.
""",
        "data": merged
    }


def handle_yoy(data):
    usa = data["usa"].copy()
    usa["YoY"] = usa["CPI"].pct_change() * 100

    last_yoy = usa["YoY"].iloc[-1]

    return {
        "type": "text",
        "content": f"Latest YoY inflation (USA): **{last_yoy:.2f}%**",
        "data": usa
    }


def handle_liquidity_trend(data):
    df = data["liquidity"].copy()
    usa_trend = df["USA_Liquidity"].iloc[-1] - df["USA_Liquidity"].iloc[-2]

    return {
        "type": "text",
        "content": f"USA Liquidity last movement: **{usa_trend:+.2f}**",
        "data": df
    }


def handle_global_inflation(data):
    df = data["global"]
    latest = df[df["Year"] == df["Year"].max()].sort_values("Inflation", ascending=False)

    top = latest.iloc[0]
    return {
        "type": "text",
        "content": f"Highest inflation: **{top['Country']} ({top['Inflation']}%)**",
        "data": latest
    }


def handle_correlation(data):
    usa = data["usa"]["CPI"]
    ind = data["india"]["CPI"]

    corr = np.corrcoef(usa[:len(ind)], ind[:len(usa)])[0,1]

    return {
        "type": "text",
        "content": f"USA–India CPI correlation: **{corr:.3f}**",
        "data": None
    }


# ============================================================
# MAIN AGENT PROCESSOR
# ============================================================
def ai_macro_agent(query: str):
    data = load_all()
    intent = parse_intent(query)

    if intent == "compare_cpi":
        return handle_compare_cpi(data)

    if intent == "yoy":
        return handle_yoy(data)

    if intent == "liquidity_trend":
        return handle_liquidity_trend(data)

    if intent == "global_inflation":
        return handle_global_inflation(data)

    if intent == "correlation":
        return handle_correlation(data)

    # fallback
    return {
        "type": "text",
        "content": "I didn’t fully understand your question, but I can answer about CPI, inflation, Liquidity, YoY, comparisons, correlations."
    }
