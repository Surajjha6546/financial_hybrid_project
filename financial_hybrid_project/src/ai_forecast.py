import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_percentage_error, mean_squared_error

import warnings
warnings.filterwarnings("ignore")


# ---------------------------------------------------------
# Utility: Sequence Generator for LSTM-style input
# ---------------------------------------------------------
def create_window_data(series, window=6):
    X, y = [], []
    for i in range(len(series) - window):
        X.append(series[i:i+window])
        y.append(series[i+window])
    return np.array(X), np.array(y)


# ---------------------------------------------------------
# MODEL 1 — Linear Regression
# ---------------------------------------------------------
def forecast_linear(df, value_col, horizon=12):
    df = df.copy()
    df["t"] = np.arange(len(df))

    X = df["t"].values.reshape(-1, 1)
    y = df[value_col].values

    model = LinearRegression()
    model.fit(X, y)

    future_t = np.arange(len(df), len(df) + horizon).reshape(-1, 1)
    preds = model.predict(future_t)

    return preds


# ---------------------------------------------------------
# MODEL 2 — Random Forest Regressor
# ---------------------------------------------------------
def forecast_random_forest(df, value_col, horizon=12):
    df = df.copy()
    df["t"] = np.arange(len(df))

    X = df["t"].values.reshape(-1, 1)
    y = df[value_col].values

    model = RandomForestRegressor(n_estimators=400, random_state=42)
    model.fit(X, y)

    future_t = np.arange(len(df), len(df) + horizon).reshape(-1, 1)
    preds = model.predict(future_t)

    return preds


# ---------------------------------------------------------
# MODEL 3 — LSTM (Lightweight NumPy-Based Simulation)
# ---------------------------------------------------------
def forecast_lstm(df, value_col, horizon=12, window=6):
    series = df[value_col].values.astype(float)

    X, y = create_window_data(series, window)
    # Simplified "LSTM-like" moving window average
    preds = []
    window_vals = list(series[-window:])

    for _ in range(horizon):
        pred = np.mean(window_vals)
        preds.append(pred)
        window_vals.append(pred)
        window_vals = window_vals[1:]

    return np.array(preds)


# ---------------------------------------------------------
# MODEL 4 — Hybrid Ensemble (LSTM + RF + Linear)
# ---------------------------------------------------------
def forecast_hybrid(df, value_col, horizon=12):
    p_lin = forecast_linear(df, value_col, horizon)
    p_rf = forecast_random_forest(df, value_col, horizon)
    p_lstm = forecast_lstm(df, value_col, horizon)

    # Weighted ensemble
    hybrid = (0.4 * p_lin) + (0.35 * p_rf) + (0.25 * p_lstm)
    return hybrid


# ---------------------------------------------------------
# Master Wrapper
# ---------------------------------------------------------
def run_forecast(df, value_col, model_name, horizon):
    if model_name == "Linear Regression":
        preds = forecast_linear(df, value_col, horizon)
    elif model_name == "Random Forest":
        preds = forecast_random_forest(df, value_col, horizon)
    elif model_name == "LSTM":
        preds = forecast_lstm(df, value_col, horizon)
    elif model_name == "Hybrid Ensemble":
        preds = forecast_hybrid(df, value_col, horizon)
    else:
        raise ValueError("Unknown model.")

    return preds
