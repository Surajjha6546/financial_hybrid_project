import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_anomalies(df: pd.DataFrame, value_col: str):
    """
    Detect anomalies in any time-series using IsolationForest.

    Parameters:
        df: DataFrame with columns ["Date", value_col]
        value_col: column name to detect anomalies on

    Returns:
        DataFrame with:
            - Date
            - value_col
            - anomaly (1 = normal, -1 = anomaly)
            - score (lower = more abnormal)
    """
    if df is None or len(df) < 5:
        return None

    df = df.copy()
    df = df.dropna(subset=[value_col])
    df = df.sort_values("Date")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Prepare values
    values = df[value_col].values.reshape(-1, 1)

    # Train Isolation Forest
    model = IsolationForest(
        n_estimators=300,
        contamination=0.1,   # 10% anomalies
        random_state=42
    )
    model.fit(values)

    df["anomaly"] = model.predict(values)
    df["score"] = model.decision_function(values)

    return df
