def compute_risk_score(cpi, liq, vol, rate, w_cpi, w_liq, w_vol, w_rate):
    """
    Simple weighted risk score from 4 normalized factors (0-100).
    Returns a value clamped to [0, 100].
    """
    score = (
        cpi * w_cpi +
        liq * w_liq +
        vol * w_vol +
        rate * w_rate
    )

    # Clamp between 0 and 100
    if score < 0:
        score = 0
    if score > 100:
        score = 100

    return score
