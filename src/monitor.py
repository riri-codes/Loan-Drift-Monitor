# AI-assisted: generated with Claude
"""Monitor one scenario: input drift, shift, performance, calibration and SHAP."""
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import chi2_contingency, ks_2samp
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from src.data_contract import check
from src.scenarios import NAMES, build

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "runs"
NUMBERS = ["age", "annual_income", "loan_amount", "credit_utilization",
           "account_age_days", "credit_score", "existing_loans", "latency_ms"]
LABELS = ["employment_type", "channel", "region", "device", "tier", "income_verified"]
MODEL = ["age", "annual_income", "loan_amount", "credit_utilization", "account_age_days",
         "credit_score", "existing_loans", "income_verified", "employment_type", "channel"]
CODES = {"employment_type": ["Salaried", "Self-Employed", "Gig", "Informal"],
         "channel": ["Mobile", "Web", "Branch"]}

def prepare(data):
    X = data[MODEL].copy()
    for column, values in CODES.items():
        X[column] = pd.Categorical(X[column], categories=values).codes
    return X

def new_model():
    return xgb.XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.05,
                             random_state=42)

def psi(reference, current):
    reference, current = pd.Series(reference), pd.Series(current)
    if pd.api.types.is_numeric_dtype(reference) and reference.nunique() > 10:
        edges = np.unique(reference.quantile(np.linspace(0, 1, 11)).to_numpy())
        edges[0], edges[-1] = -np.inf, np.inf
        reference, current = pd.cut(reference, edges), pd.cut(current, edges)
    a, b = reference.value_counts(normalize=True).align(
        current.value_counts(normalize=True), fill_value=0)
    a, b = a.clip(lower=1e-4), b.clip(lower=1e-4)
    return float(((b - a) * np.log(b / a)).sum())

def ece(actual, predicted):
    """Expected calibration error over 10 risk bands."""
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    band = np.minimum((predicted * 10).astype(int), 9)
    return float(sum(abs(actual[band == i].mean() - predicted[band == i].mean())
                     * (band == i).mean() for i in np.unique(band)))

def level(value, amber, red):
    return "Red" if value > red else "Amber" if value > amber else "Green"

def shap_share(model, X):
    values = model.get_booster().predict(xgb.DMatrix(X), pred_contribs=True)[:, :-1]
    mean = np.abs(values).mean(axis=0)
    return pd.Series(mean / mean.sum(), index=X.columns)

def shift_auc(reference, current):
    X = pd.concat([reference, current], ignore_index=True)
    y = np.r_[np.zeros(len(reference)), np.ones(len(current))]
    folds = StratifiedKFold(5, shuffle=True, random_state=42)
    p = cross_val_predict(new_model(), X, y, cv=folds, method="predict_proba")[:, 1]
    return float(roc_auc_score(y, p))

def run(name):
    data = build(name)
    reference = data[data["month"] <= 3]
    model = new_model().fit(prepare(reference), reference["default"])
    ref_share = shap_share(model, prepare(reference))
    months, features, base = [], [], None
    for month in range(4, 13):
        current = data[data["month"] == month]
        problems = check(current, reference)
        p = model.predict_proba(prepare(current))[:, 1]
        share = shap_share(model, prepare(current))
        for f in NUMBERS + LABELS:
            if f in NUMBERS:
                p_value = ks_2samp(reference[f], current[f]).pvalue
            else:
                counts = pd.concat([reference[f].value_counts(),
                                    current[f].value_counts()], axis=1).fillna(0)
                p_value = chi2_contingency(counts)[1]
            value = psi(reference[f], current[f])
            features.append({"month": month, "feature": f, "psi": value, "p_value": p_value,
                             "status": level(value, 0.10, 0.25),
                             "shap_ref": ref_share.get(f), "shap_now": share.get(f)})
        row = {"month": month, "contract": "FAIL" if problems else "PASS",
               "problems": "; ".join(problems),
               "shift_auc": shift_auc(prepare(reference), prepare(current)),
               "auc": roc_auc_score(current["default"], p),
               "actual": current["default"].mean(), "expected": p.mean(),
               "ece": ece(current["default"], p)}
        base = base or row
        row["shift_status"] = level(row["shift_auc"], 0.55, 0.65)
        row["performance_status"] = level(abs(row["actual"] - row["expected"]), 0.02, 0.05)
        row["calibration_status"] = level(row["ece"] - base["ece"], 0.02, 0.05)
        months.append(row)

    OUT.mkdir(parents=True, exist_ok=True)
    months, features = pd.DataFrame(months), pd.DataFrame(features)
    months.to_csv(OUT / f"{name}_months.csv", index=False)
    features.to_csv(OUT / f"{name}_features.csv", index=False)

    fig, axis = plt.subplots(figsize=(6, 5))
    for month in [6, 12]:
        current = data[data["month"] == month]
        p = model.predict_proba(prepare(current))[:, 1]
        groups = current.assign(p=p, band=np.minimum((p * 10).astype(int), 9))
        points = groups.groupby("band")[["p", "default"]].mean()
        axis.plot(points["p"], points["default"], marker="o", label=f"month {month}")
    axis.plot([0, 1], [0, 1], "--", color="grey", label="perfect")
    axis.set(xlabel="Predicted risk", ylabel="Actual default rate",
             title=f"Reliability: {name}")
    axis.legend()
    fig.savefig(OUT / f"{name}_reliability.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return months, features

if __name__ == "__main__":
    for name in sys.argv[1:] or NAMES:
        months, _ = run(name)
        print(f"\n== {name}")
        print(months.drop(columns="problems").round(3).to_string(index=False))
