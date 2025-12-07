import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.arima.model import ARIMA

try:
    from prophet import Prophet
    prophet_available = True
except:
    prophet_available = False


# -------------------------
# 1. Linear Regression Forecast
# -------------------------

def forecast_linear(df, column="CPI", periods=6):
    df = df.copy()
    df = df.dropna(subset=[column])

    df["t"] = np.arange(len(df))
    X = df["t"].values.reshape(-1, 1)
    y = df[column].values

    model = LinearRegression()
    model.fit(X, y)

    future_t = np.arange(len(df), len(df) + periods).reshape(-1, 1)
    forecast = model.predict(future_t)

    return pd.DataFrame({
        "Period": np.arange(1, periods + 1),
        "Forecast": forecast
    })


# -------------------------
# 2. ARIMA Forecast
# -------------------------

def forecast_arima(df, column="CPI", periods=6):
    df = df.copy()
    df = df.dropna(subset=[column])

    model = ARIMA(df[column], order=(2, 1, 2))
    fitted = model.fit()

    forecast = fitted.forecast(steps=periods)

    return pd.DataFrame({
        "Period": np.arange(1, periods + 1),
        "Forecast": forecast
    })


# -------------------------
# 3. Prophet Forecast
# -------------------------

def forecast_prophet(df, column="CPI", periods=6):
    if not prophet_available:
        raise ImportError("Prophet is not installed.")

    data = df.copy()
    data = data.rename(columns={"Date": "ds", column: "y"})

    model = Prophet()
    model.fit(data)

    future = model.make_future_dataframe(periods=periods, freq="M")
    forecast = model.predict(future)

    return forecast[["ds", "yhat"]].tail(periods).rename(columns={"ds": "Date", "yhat": "Forecast"})
