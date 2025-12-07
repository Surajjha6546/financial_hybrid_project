"""Simple macro risk scoring model."""

def compute_risk_score(cpi_score: float,
                       liquidity_score: float,
                       volatility_score: float,
                       rate_score: float,
                       w_cpi: float = 0.4,
                       w_liq: float = 0.3,
                       w_vol: float = 0.2,
                       w_rate: float = 0.1) -> float:
    total_w = w_cpi + w_liq + w_vol + w_rate
    if total_w == 0:
        raise ValueError('Sum of weights cannot be zero')
    # normalize weights
    w_cpi /= total_w
    w_liq /= total_w
    w_vol /= total_w
    w_rate /= total_w
    score = (
        w_cpi * cpi_score
        + w_liq * liquidity_score
        + w_vol * volatility_score
        + w_rate * rate_score
    )
    return float(score)
