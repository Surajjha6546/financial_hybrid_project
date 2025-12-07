from src.risk_model import compute_risk_score

score = compute_risk_score(60, 50, 55, 45, 0.4, 0.3, 0.2, 0.1)
print("Score:", score)
