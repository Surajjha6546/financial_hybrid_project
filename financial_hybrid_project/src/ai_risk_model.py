import numpy as np
from sklearn.ensemble import RandomForestRegressor

# We keep a global model in memory to avoid retraining each time
_MODEL = None


def _train_risk_model(n_samples: int = 2000):
    """
    Train a small RandomForest model on synthetic macro-risk data.

    Features (all 0-100):
      - cpi_risk
      - liq_risk
      - vol_risk
      - rate_risk

    Target:
      - 'true' risk score = weighted combo + noise
    """
    global _MODEL

    rng = np.random.default_rng(42)

    # Random values 0–100
    X = rng.uniform(0, 100, size=(n_samples, 4))

    # Simulated "true" risk function (you can adjust weights later)
    # Heavier weight on CPI & Liquidity
    weights = np.array([0.4, 0.3, 0.2, 0.1])
    noise = rng.normal(0, 5, size=(n_samples,))

    y = X.dot(weights) + noise

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=6,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X, y)

    _MODEL = model
    return model


def get_risk_model():
    """Return a trained RandomForest model (train it lazily if needed)."""
    global _MODEL
    if _MODEL is None:
        _MODEL = _train_risk_model()
    return _MODEL


def predict_ml_risk_score(cpi_risk: float,
                          liq_risk: float,
                          vol_risk: float,
                          rate_risk: float) -> float:
    """
    Predict risk using the ML model.

    Inputs are 0–100 scaled 'risk factors' (same as your current sliders).
    """
    model = get_risk_model()
    X = np.array([[cpi_risk, liq_risk, vol_risk, rate_risk]])
    score = float(model.predict(X)[0])

    # Clip to 0–100 range for gauge compatibility
    return max(0.0, min(100.0, score))


def get_feature_importance():
    """Return feature importance as dict for visualization."""
    model = get_risk_model()
    names = ["CPI", "Liquidity", "Volatility", "Rates"]
    return dict(zip(names, model.feature_importances_.tolist()))
