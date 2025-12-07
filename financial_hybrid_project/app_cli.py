import sys
from src.data_loader import (
    load_global_inflation,
    load_india_cpi,
    load_usa_cpi_offline,
    load_liquidity,
)
from src.risk_model import compute_risk_score
from src.live_api import fetch_usa_cpi_live, LiveDataError


def menu():
    print("\n=== Financial Hybrid CLI Menu ===")
    print("1. Show USA CPI (Live FRED API)")
    print("2. Show USA CPI (Offline CSV)")
    print("3. Show India CPI (Offline CSV)")
    print("4. Show Global Inflation (Offline CSV)")
    print("5. Show Liquidity (Offline CSV)")
    print("6. Compute Risk Score")
    print("7. Exit")


def run():
    while True:
        menu()
        choice = input("Select an option: ").strip()

        if choice == "1":
            try:
                df = fetch_usa_cpi_live()
                print(df.tail())
            except LiveDataError as e:
                print("Live API unavailable:", e)

        elif choice == "2":
            df = load_usa_cpi_offline()
            print(df.tail())

        elif choice == "3":
            df = load_india_cpi()
            print(df.tail())

        elif choice == "4":
            df = load_global_inflation()
            print(df.tail())

        elif choice == "5":
            df = load_liquidity()
            print(df.tail())

        elif choice == "6":
            cpi = float(input("CPI Score (0–100): "))
            liq = float(input("Liquidity Score (0–100): "))
            vol = float(input("Volatility Score (0–100): "))
            rate = float(input("Rate Score (0–100): "))

            score = compute_risk_score(cpi, liq, vol, rate)
            print("Final Risk Score:", round(score, 2))

        elif choice == "7":
            print("Goodbye.")
            sys.exit()

        else:
            print("Invalid option.")


if __name__ == "__main__":
    run()
