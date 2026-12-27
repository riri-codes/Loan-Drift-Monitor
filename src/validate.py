# AI-assisted: generated with Claude
"""Test the monitoring system on simulated drift scenarios."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from src.concept_drift import DELAY, prepare, status as perf_status
from src.covariate_shift import shift_score, small_model, status as shift_status
from src.data_drift import psi, status as psi_status

MONTHS = range(1, 13)
# strength of change in each month: (applicant change, behaviour change)
SCENARIOS = {
    "no_drift": {m: (0, 0) for m in MONTHS},
    "sudden": {m: (1, 0) if m >= 7 else (0, 0) for m in MONTHS},
    "gradual": {m: (max(0, m - 6) / 6, 0) for m in MONTHS},
    "seasonal": {m: (1, 0) if m in (10, 11) else (0, 0) for m in MONTHS},
    "concept_only": {m: (0, 1) if m >= 7 else (0, 0) for m in MONTHS},
}

def make_month(rng, stress, behaviour, n=5000):
    income = rng.lognormal(12.9, 0.5, n) * (1 - 0.30 * stress)
    loan = rng.lognormal(12.0, 0.5, n) * (1 + 0.35 * stress)
    score = (300 + 600 * rng.beta(5, 2, n)).round()
    existing = rng.poisson(1.0 + 0.6 * stress, n)
    shares = np.array([0.60, 0.20, 0.12, 0.08]) + stress * np.array([-0.15, 0, 0.08, 0.07])
    job = rng.choice(["Salaried", "Self-Employed", "Gig", "Informal"], n, p=shares)
    logit = (-2.2 - 0.008 * (score - 730) + 1.2 * (loan / income - 0.45)
             + 0.25 * (existing - 1) + 0.5 * np.isin(job, ["Gig", "Informal"])
             + behaviour * (0.3 + 2.0 * np.clip(loan / income - 0.4, 0, 1)))
    return pd.DataFrame({
        "age": rng.integers(21, 66, n), "annual_income": income.round(-3),
        "loan_amount": loan.round(-3), "credit_score": score,
        "existing_loans": existing, "employment_type": job,
        "default": (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)})

def run(name, seed):
    rng = np.random.default_rng(seed)
    data = {m: make_month(rng, *SCENARIOS[name][m]) for m in MONTHS}
    reference = pd.concat([data[1], data[2], data[3]])
    model = small_model().fit(prepare(reference), reference["default"])
    scores = {m: model.predict_proba(prepare(data[m]))[:, 1] for m in range(4, 13)}
    base_auc = np.mean([roc_auc_score(data[m]["default"], scores[m]) for m in (4, 5, 6)])

    rows = []
    for m in range(4, 13):
        current = data[m]
        inputs = [psi_status(psi(reference[c], current[c])) for c in current.columns[:-1]]
        inputs.append(shift_status(shift_score(prepare(reference), prepare(current))))
        perf = perf_status(current["default"].mean() - scores[m].mean(),
                           base_auc - roc_auc_score(current["default"], scores[m]))
        rows.append({"scenario": name, "seed": seed, "month": m,
                     "changed": SCENARIOS[name][m] != (0, 0),
                     "input_alarm": any(s != "Green" for s in inputs),
                     "performance_alarm": perf != "Green"})
    return rows

def summarise(rows):
    """False alarms and first detection month for each scenario."""
    out = []
    for name, group in rows.groupby("scenario", sort=False):
        alarm = group["input_alarm"] | group["performance_alarm"]
        changed = group["changed"]
        row = {"scenario": name,
               "false_alarms": int((alarm & ~changed).sum()),
               "quiet_months": int((~changed).sum())}
        for kind, delay in [("input", 0), ("performance", DELAY)]:
            hits = group[group[f"{kind}_alarm"] & changed].groupby("seed")["month"].min()
            row[f"{kind}_seen_runs"] = len(hits)
            row[f"{kind}_first_known"] = hits.mean() + delay if len(hits) else None
        out.append(row)
    return pd.DataFrame(out)

def main():
    root = Path(__file__).resolve().parents[1]
    rows = pd.DataFrame([r for name in SCENARIOS for seed in (1, 2, 3, 4, 5)
                         for r in run(name, seed)])
    summary = summarise(rows)
    rows.to_csv(root / "reports" / "validation_months.csv", index=False)
    summary.to_csv(root / "reports" / "validation_summary.csv", index=False)
    print(summary.to_string(index=False))

if __name__ == "__main__":
    main()
