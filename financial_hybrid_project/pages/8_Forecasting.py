import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
from math import sqrt
from statsmodels.tsa.arima.model import ARIMA
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

# Prophet (optional)
try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except Exception:
    PROPHET_AVAILABLE = False

from src.auth_manager import require_login
from src.db_manager import get_india_cpi_df, get_usa_cpi_df, get_liquidity_df

# ---------------- AUTH ----------------
require_login()

st.title("🔮 Forecast Studio — CPI & Liquidity")

# ---------------- LOAD DATA ----------------
df_india = get_india_cpi_df().copy()
df_usa = get_usa_cpi_df().copy()
df_liq = get_liquidity_df().copy()

for df in (df_india, df_usa, df_liq):
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df.dropna(subset=["Date"], inplace=True)
    df.sort_values("Date", inplace=True)

datasets = {
    "India CPI": (df_india, "CPI"),
    "USA CPI": (df_usa, "CPI"),
    "India Liquidity": (df_liq, "India_Liquidity"),
    "USA Liquidity": (df_liq, "USA_Liquidity"),
}

# ---------------- BASIC CONTROLS ----------------
st.subheader("🎛 Series & Parameters")

series_name = st.selectbox("Select series to forecast", list(datasets.keys()))

base_df, col = datasets[series_name]
if col not in base_df.columns:
    st.error(f"Column '{col}' not found in dataset.")
    st.stop()

df = base_df[["Date", col]].dropna().copy()
df.rename(columns={col: "value"}, inplace=True)

if len(df) < 8:
    st.error("Not enough data points to run forecasting models (need at least ~8).")
    st.dataframe(df)
    st.stop()

horizon = st.slider("Forecast horizon (periods)", 3, 24, 12)
ma_window = st.slider("Moving average window", 2, 12, 4)

st.markdown("---")

# ---------------- PREP: MOVING AVERAGE ----------------
df["MA"] = df["value"].rolling(ma_window).mean()

# Tabs for the studio
tab_overview, tab_arima, tab_prophet, tab_lr, tab_compare, tab_raw = st.tabs(
    [
        "📊 Overview",
        "📈 ARIMA",
        "📉 Prophet",
        "📐 Linear Regression",
        "🧪 Model Comparison",
        "📄 Raw Data",
    ]
)

# Utility to build future dates (keep it monthly for simplicity)
def build_future_dates(df, horizon):
    last_date = df["Date"].iloc[-1]
    return pd.date_range(last_date, periods=horizon + 1, freq="M")[1:]

# =====================================================================
# MODEL HELPERS
# =====================================================================

def arima_forecast(df, horizon):
    """Fit a simple ARIMA and return forecast + CI + in-sample fitted."""
    try:
        series = df["value"]
        model = ARIMA(series, order=(2, 1, 1))
        fitted = model.fit()

        # Out-of-sample forecast
        fc = fitted.get_forecast(steps=horizon)
        fc_mean = fc.predicted_mean
        ci = fc.conf_int(alpha=0.2)  # 80% band

        future_dates = build_future_dates(df, horizon)

        out_df = pd.DataFrame(
            {
                "Date": future_dates,
                "Forecast": fc_mean.values,
                "Lower": ci.iloc[:, 0].values,
                "Upper": ci.iloc[:, 1].values,
            }
        )

        # In-sample fitted values for metrics
        fitted_vals = fitted.fittedvalues
        # align lengths
        fitted_vals = pd.Series(fitted_vals, index=series.index[-len(fitted_vals):])
        return out_df, fitted_vals

    except Exception as e:
        return None, None


def prophet_forecast(df, horizon):
    """Prophet forecast with CI + in-sample metrics."""
    if not PROPHET_AVAILABLE:
        return None, None

    try:
        df_p = df.rename(columns={"Date": "ds", "value": "y"})
        model = Prophet()
        model.fit(df_p)

        future = model.make_future_dataframe(periods=horizon, freq="M")
        fc = model.predict(future)

        out_df = fc[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()
        out_df.rename(
            columns={"ds": "Date", "yhat": "Forecast", "yhat_lower": "Lower", "yhat_upper": "Upper"},
            inplace=True,
        )

        # in-sample part for metrics
        in_sample = out_df.iloc[: len(df)]
        fitted_vals = pd.Series(in_sample["Forecast"].values, index=df.index)
        return out_df.iloc[len(df):], fitted_vals  # return only future for plotting

    except Exception:
        return None, None


def lr_forecast(df, horizon):
    """Linear regression on time index."""
    try:
        df_lr = df.copy()
        df_lr["t"] = np.arange(len(df_lr))
        X = df_lr[["t"]]
        y = df_lr["value"]

        model = LinearRegression()
        model.fit(X, y)

        # Forecast future
        future_t = np.arange(len(df_lr), len(df_lr) + horizon)
        future_y = model.predict(future_t.reshape(-1, 1))
        future_dates = build_future_dates(df, horizon)

        out_df = pd.DataFrame({"Date": future_dates, "Forecast": future_y})

        # In-sample fitted
        fitted_vals = pd.Series(model.predict(X), index=df.index)
        return out_df, fitted_vals

    except Exception:
        return None, None


def compute_metrics(actual, fitted):
    """RMSE, MAE, MAPE given aligned series."""
    if fitted is None or len(fitted) == 0:
        return np.nan, np.nan, np.nan

    # align index
    n = min(len(actual), len(fitted))
    y_true = actual.iloc[-n:]
    y_pred = fitted.iloc[-n:]

    rmse = sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100 if (y_true != 0).any() else np.nan
    return rmse, mae, mape


# =====================================================================
# TAB: OVERVIEW (History + MA)
# =====================================================================
with tab_overview:
    st.subheader("📉 History + Moving Average")

    fig_ma = go.Figure()
    fig_ma.add_trace(
        go.Scatter(
            x=df["Date"], y=df["value"], mode="lines+markers", name=col
        )
    )
    fig_ma.add_trace(
        go.Scatter(
            x=df["Date"], y=df["MA"], mode="lines", name=f"MA ({ma_window})"
        )
    )

    fig_ma.update_layout(
        template="plotly_dark",
        title=f"{series_name} History + Moving Average",
        xaxis_title="Date",
        yaxis_title="Index",
    )
    st.plotly_chart(fig_ma, use_container_width=True)

# =====================================================================
# TAB: ARIMA
# =====================================================================
with tab_arima:
    st.subheader("📈 ARIMA Forecast")

    arima_fc, arima_fit = arima_forecast(df, horizon)
    if arima_fc is None:
        st.error("ARIMA failed on this series. Try another model or series.")
    else:
        fig_a = go.Figure()

        fig_a.add_trace(
            go.Scatter(
                x=df["Date"], y=df["value"], mode="lines+markers", name="Historical"
            )
        )

        fig_a.add_trace(
            go.Scatter(
                x=arima_fc["Date"],
                y=arima_fc["Forecast"],
                mode="lines+markers",
                name="ARIMA Forecast",
            )
        )

        fig_a.add_trace(
            go.Scatter(
                x=arima_fc["Date"],
                y=arima_fc["Upper"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
            )
        )
        fig_a.add_trace(
            go.Scatter(
                x=arima_fc["Date"],
                y=arima_fc["Lower"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                name="Confidence Band",
            )
        )

        fig_a.update_layout(
            template="plotly_dark",
            title=f"{series_name} — ARIMA {horizon}-step Forecast",
            xaxis_title="Date",
            yaxis_title="Value",
        )
        st.plotly_chart(fig_a, use_container_width=True)

        rmse, mae, mape = compute_metrics(df["value"], arima_fit)
        st.write(f"**RMSE:** {rmse:.3f}  |  **MAE:** {mae:.3f}  |  **MAPE:** {mape:.2f}%")

# =====================================================================
# TAB: PROPHET
# =====================================================================
with tab_prophet:
    st.subheader("📉 Prophet Forecast")

    if not PROPHET_AVAILABLE:
        st.error("Prophet is not installed. Install with `pip install prophet` to use this model.")
    else:
        prop_fc, prop_fit = prophet_forecast(df, horizon)
        if prop_fc is None:
            st.error("Prophet failed on this series.")
        else:
            fig_p = go.Figure()
            fig_p.add_trace(
                go.Scatter(
                    x=df["Date"],
                    y=df["value"],
                    mode="lines+markers",
                    name="Historical",
                )
            )
            # future part only
            fig_p.add_trace(
                go.Scatter(
                    x=prop_fc["Date"],
                    y=prop_fc["Forecast"],
                    mode="lines+markers",
                    name="Prophet Forecast",
                )
            )
            fig_p.add_trace(
                go.Scatter(
                    x=prop_fc["Date"],
                    y=prop_fc["Upper"],
                    mode="lines",
                    line=dict(width=0),
                    showlegend=False,
                )
            )
            fig_p.add_trace(
                go.Scatter(
                    x=prop_fc["Date"],
                    y=prop_fc["Lower"],
                    mode="lines",
                    line=dict(width=0),
                    fill="tonexty",
                    name="Confidence Band",
                )
            )

            fig_p.update_layout(
                template="plotly_dark",
                title=f"{series_name} — Prophet {horizon}-step Forecast",
                xaxis_title="Date",
                yaxis_title="Value",
            )
            st.plotly_chart(fig_p, use_container_width=True)

            rmse, mae, mape = compute_metrics(df["value"], prop_fit)
            st.write(f"**RMSE:** {rmse:.3f}  |  **MAE:** {mae:.3f}  |  **MAPE:** {mape:.2f}%")

# =====================================================================
# TAB: LINEAR REGRESSION
# =====================================================================
with tab_lr:
    st.subheader("📐 Linear Regression Forecast")

    lr_fc, lr_fit = lr_forecast(df, horizon)
    if lr_fc is None:
        st.error("Linear regression failed on this series.")
    else:
        fig_lr = go.Figure()
        fig_lr.add_trace(
            go.Scatter(
                x=df["Date"], y=df["value"], mode="lines+markers", name="Historical"
            )
        )
        fig_lr.add_trace(
            go.Scatter(
                x=lr_fc["Date"],
                y=lr_fc["Forecast"],
                mode="lines+markers",
                name="LR Forecast",
            )
        )

        fig_lr.update_layout(
            template="plotly_dark",
            title=f"{series_name} — Linear Regression {horizon}-step Forecast",
            xaxis_title="Date",
            yaxis_title="Value",
        )
        st.plotly_chart(fig_lr, use_container_width=True)

        rmse, mae, mape = compute_metrics(df["value"], lr_fit)
        st.write(f"**RMSE:** {rmse:.3f}  |  **MAE:** {mae:.3f}  |  **MAPE:** {mape:.2f}%")

# =====================================================================
# TAB: MODEL COMPARISON
# =====================================================================
with tab_compare:
    st.subheader("🧪 Model Comparison")

    models = {}
    metrics = []

    # ARIMA
    arima_fc, arima_fit = arima_forecast(df, horizon)
    if arima_fc is not None:
        models["ARIMA"] = arima_fc
        rmse, mae, mape = compute_metrics(df["value"], arima_fit)
        metrics.append(["ARIMA", rmse, mae, mape])

    # Prophet
    if PROPHET_AVAILABLE:
        prop_fc, prop_fit = prophet_forecast(df, horizon)
        if prop_fc is not None:
            models["Prophet"] = prop_fc
            rmse, mae, mape = compute_metrics(df["value"], prop_fit)
            metrics.append(["Prophet", rmse, mae, mape])

    # Linear Regression
    lr_fc, lr_fit = lr_forecast(df, horizon)
    if lr_fc is not None:
        models["LinearReg"] = lr_fc
        rmse, mae, mape = compute_metrics(df["value"], lr_fit)
        metrics.append(["LinearReg", rmse, mae, mape])

    if not models:
        st.error("No model could be fit for this series.")
    else:
        fig_cmp = go.Figure()

        # Historical
        fig_cmp.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["value"],
                mode="lines+markers",
                name="Historical",
            )
        )

        for name, mdf in models.items():
            fig_cmp.add_trace(
                go.Scatter(
                    x=mdf["Date"],
                    y=mdf["Forecast"],
                    mode="lines+markers",
                    name=name,
                )
            )

        fig_cmp.update_layout(
            template="plotly_dark",
            title=f"{series_name} — Model Comparison ({horizon} steps)",
            xaxis_title="Date",
            yaxis_title="Value",
        )
        st.plotly_chart(fig_cmp, use_container_width=True)

        if metrics:
            df_metrics = pd.DataFrame(
                metrics, columns=["Model", "RMSE", "MAE", "MAPE (%)"]
            )
            st.subheader("📊 Error Metrics (lower is better)")
            st.dataframe(df_metrics.style.format({"RMSE": "{:.3f}", "MAE": "{:.3f}", "MAPE (%)": "{:.2f}"}))

# =====================================================================
# TAB: RAW DATA
# =====================================================================
with tab_raw:
    st.subheader("📄 Underlying Series")
    st.dataframe(df, use_container_width=True)

st.success("✅ Forecast Studio ready. All models + comparison restored.")
