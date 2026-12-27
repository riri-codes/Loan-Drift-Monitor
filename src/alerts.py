# AI-assisted: generated with Claude
"""Turn monitoring results into monthly actions, then test a retrained model."""
from pathlib import Path
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score
from src.concept_drift import DELAY, prepare
from src.covariate_shift import small_model

def decide(input_statuses, performance_status):
    """input_statuses: monthly input alerts, oldest first.
    performance_status: newest alert from outcomes known so far (or None)."""
    if performance_status == "Red":
        return "RETRAIN: build a candidate model"
    if input_statuses[-2:] == ["Red", "Red"]:
        return "INVESTIGATE: repeated red input alerts"
    if input_statuses[-1] != "Green" or performance_status == "Amber":
        return "WATCH: review this month"
    return "OK"

def worst(statuses):
    return max(statuses, key=["Green", "Amber", "Red"].index)

def main():
    root = Path(__file__).resolve().parents[1]
    reports = root / "reports"
    drift = pd.read_csv(reports / "data_drift.csv")
    shift = pd.read_csv(reports / "covariate_shift.csv").set_index("month")
    performance = pd.read_csv(reports / "concept_drift.csv").set_index("month")

    inputs, rows = [], []
    for month in range(4, 13):
        psi_status = worst(drift[drift["month"] == month]["status"])
        inputs.append(worst([psi_status, shift.loc[month, "status"]]))
        known = month - DELAY  # newest month whose outcomes are known
        perf = performance.loc[known, "status"] if known in performance.index else None
        rows.append({"month": month, "input_alert": inputs[-1],
                     "outcomes_known_for": known if perf else None,
                     "performance_alert": perf or "Not yet",
                     "action": decide(inputs, perf)})
    alerts = pd.DataFrame(rows)
    alerts.to_csv(reports / "alerts.csv", index=False)
    print(alerts.to_string(index=False))

    triggered = alerts[alerts["action"].str.startswith("RETRAIN")]
    if triggered.empty:
        return
    now = int(triggered["month"].iloc[0])
    last_known = now - DELAY
    data = pd.read_csv(root / "data" / "loans_monthly.csv")
    old = data[data["month"] <= 3]
    new = data[data["month"].between(last_known - 2, last_known)]
    later = data[data["month"] > last_known]  # only known afterwards in real life

    results = []
    for name, train in [("current", old), ("candidate", new)]:
        model = small_model().fit(prepare(train), train["default"])
        p = model.predict_proba(prepare(later))[:, 1]
        results.append({"model": name, "auc": roc_auc_score(later["default"], p),
                        "brier": brier_score_loss(later["default"], p),
                        "gap": later["default"].mean() - p.mean()})
    results = pd.DataFrame(results).round(3)
    results.to_csv(reports / "retraining.csv", index=False)
    print(f"\nTriggered in month {now}. Test on months {last_known + 1}-12:")
    print(results.to_string(index=False))
    better = results.loc[1, "brier"] < results.loc[0, "brier"]
    enough = abs(results.loc[1, "gap"]) <= 0.05
    verdict = ("ready for human approval" if better and enough else
               "better, but NOT good enough to release" if better else "rejected")
    print("Candidate is", verdict)

if __name__ == "__main__":
    main()
