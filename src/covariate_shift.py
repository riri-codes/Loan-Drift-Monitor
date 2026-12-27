# AI-assisted: generated with Claude
"""Covariate shift (old vs new classifier) and feature importance drift (SHAP)."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from src.concept_drift import FEATURES, prepare

def small_model():
    return xgb.XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.05,
                             random_state=42)

def shift_score(reference, current):
    """AUC for telling old rows from new ones. About 0.5 means they look alike."""
    X = pd.concat([reference, current], ignore_index=True)
    y = np.r_[np.zeros(len(reference)), np.ones(len(current))]
    folds = StratifiedKFold(5, shuffle=True, random_state=42)
    p = cross_val_predict(small_model(), X, y, cv=folds, method="predict_proba")[:, 1]
    return float(roc_auc_score(y, p))

def status(auc):
    if auc > 0.65:
        return "Red"
    return "Amber" if auc > 0.55 else "Green"

def importance(model, X):
    """Share of total SHAP influence for each feature."""
    values = model.get_booster().predict(xgb.DMatrix(X), pred_contribs=True)[:, :-1]
    mean = np.abs(values).mean(axis=0)
    return pd.Series(mean / mean.sum(), index=X.columns)

def main():
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "data" / "loans_monthly.csv")
    reference = data[data["month"] <= 3]
    model = small_model().fit(prepare(reference), reference["default"])

    shifts, shares = [], {"reference": importance(model, prepare(reference))}
    for month in range(4, 13):
        current = data[data["month"] == month]
        score = shift_score(prepare(reference), prepare(current))
        shifts.append({"month": month, "shift_auc": score, "status": status(score)})
        shares[month] = importance(model, prepare(current))

    shifts = pd.DataFrame(shifts)
    shares = pd.DataFrame(shares).T
    shifts.to_csv(root / "reports" / "covariate_shift.csv", index=False)
    shares.to_csv(root / "reports" / "importance_drift.csv", index_label="month")
    print(shifts.round(3).to_string(index=False))
    print("\nFeature importance share\n", shares.loc[["reference", 6, 9, 12], FEATURES]
          .round(3).to_string())

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 8))
    top.plot(shifts["month"], shifts["shift_auc"], marker="o")
    top.axhline(0.55, color="orange", linestyle="--")
    top.axhline(0.65, color="red", linestyle="--")
    top.set_ylabel("Old vs new AUC")
    shares.drop(index="reference").plot(ax=bottom, marker="o")
    bottom.set_ylabel("Share of SHAP influence")
    bottom.set_xlabel("Month")
    fig.savefig(root / "reports" / "covariate_shift.png", dpi=150, bbox_inches="tight")

if __name__ == "__main__":
    main()
