# AI-assisted: generated with Claude
"""Track whether the default model's predictions get worse over time."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import xgboost as xgb
from sklearn.metrics import brier_score_loss, roc_auc_score

DELAY = 3  # assumption: true outcomes are known 3 months later
FEATURES = ["age", "annual_income", "loan_amount", "credit_score",
            "existing_loans", "employment_type"]

def prepare(data):
    """Turn job type into numbers the same way every time."""
    X = data[FEATURES].copy()
    jobs = ["Salaried", "Self-Employed", "Gig", "Informal"]
    X["employment_type"] = pd.Categorical(X["employment_type"], categories=jobs).codes
    return X

def status(gap, auc_drop):
    """Alert from the prediction gap (actual minus expected) and the fall in AUC."""
    if abs(gap) > 0.05 or auc_drop > 0.07:
        return "Red"
    if abs(gap) > 0.02 or auc_drop > 0.03:
        return "Amber"
    return "Green"

def main():
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "data" / "loans_monthly.csv")
    train = data[data["month"] <= 3]
    model = xgb.XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.05,
                              random_state=42)
    model.fit(prepare(train), train["default"])

    rows = []
    for month in range(4, 13):
        current = data[data["month"] == month]
        p = model.predict_proba(prepare(current))[:, 1]
        rows.append({"month": month, "auc": roc_auc_score(current["default"], p),
                     "expected_default": p.mean(),
                     "actual_default": current["default"].mean(),
                     "brier": brier_score_loss(current["default"], p),
                     "known_in_month": month + DELAY})
    result = pd.DataFrame(rows)
    baseline_auc = result.loc[result["month"] <= 6, "auc"].mean()
    result["gap"] = result["actual_default"] - result["expected_default"]
    result["status"] = [status(g, baseline_auc - a)
                        for g, a in zip(result["gap"], result["auc"])]
    result.round(3).to_csv(root / "reports" / "concept_drift.csv", index=False)
    print(result.round(3).to_string(index=False))

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    top.plot(result["month"], result["expected_default"], marker="o", label="expected")
    top.plot(result["month"], result["actual_default"], marker="o", label="actual")
    top.set_ylabel("Default rate")
    top.legend()
    bottom.plot(result["month"], result["auc"], marker="o")
    bottom.set_ylabel("AUC")
    bottom.set_xlabel("Month")
    fig.savefig(root / "reports" / "concept_drift.png", dpi=150, bbox_inches="tight")

if __name__ == "__main__":
    main()
