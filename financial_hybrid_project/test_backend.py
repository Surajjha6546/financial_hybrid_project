from src.data_loader import load_csv
from src.risk_model import compute_risk_score

print("=== TEST 1: CSV Loading ===")

try:
    df_global = load_csv("global_inflation.csv")
    print("Global inflation loaded:")
    print(df_global.head(), "\n")
except Exception as e:
    print("Global inflation CSV error:", e)

try:
    df_india = load_csv("india_cpi.csv")
    print("India CPI loaded:")
    print(df_india.head(), "\n")
except Exception as e:
    print("India CPI CSV error:", e)

try:
    df_usa = load_csv("usa_cpi_backup.csv")
    print("USA CPI backup loaded:")
    print(df_usa.head(), "\n")
except Exception as e:
    print("USA CPI backup CSV error:", e)

try:
    df_liq = load_csv("liquidity_data.csv")
    print("Liquidity data loaded:")
    print(df_liq.head(), "\n")
except Exception as e:
    print("Liquidity CSV error:", e)


print("=== TEST 2: Risk Model ===")
try:
    score = compute_risk_score(
        cpi_score=60,
        liquidity_score=50,
        volatility_score=55,
        rate_score=45
    )
    print("Risk Score =", round(score, 2))
except Exception as e:
    print("Risk model error:", e)
