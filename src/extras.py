# AI-assisted: generated with Claude
"""Alert history log, SHAP by cohort, and the validation scorecard."""
import pandas as pd
from src.gate import COHORTS, DELAY
from src.monitor import OUT, ROOT, new_model, prepare, shap_share
from src.scenarios import NAMES, build

# first and last month in which each scenario really changes
TRUTH = {"no_drift": None, "sudden": (7, 12), "gradual": (7, 12), "seasonal": (10, 11),
         "behaviour_only": (7, 12), "mobile_failure": (7, 12), "data_bug": (8, 12)}

def alert_log(name):
    """Raw breaches next to the decision actually taken."""
    read = lambda kind: pd.read_csv(OUT / f"{name}_{kind}.csv")
    months, slices, gates = read("months").set_index("month"), read("slices"), read("gates")
    red = slices[(slices["status"] == "Red") & slices["cohort"].isin(COHORTS)]
    rows = []
    for g in gates.itertuples():
        known = g.month - DELAY
        outcome = known >= 4 and (months.loc[known, "performance_status"] == "Red"
                                  or known in set(red["month"]))
        raw = (months.loc[g.month, "shift_status"] == "Red" or outcome
               or months.loc[g.month, "contract"] == "FAIL")
        confirmed = not g.action.startswith(("NORMAL", "WATCH"))
        rows.append({"month": g.month, "raw_breach": bool(raw), "confirmed_alert": confirmed,
                     "held_back": bool(raw) and not confirmed, "decision": g.action})
    log = pd.DataFrame(rows)
    log.to_csv(OUT / f"{name}_alert_log.csv", index=False)
    return log

def shap_by_cohort(name):
    """Feature influence per cohort: baseline months against month 12."""
    data = build(name)
    reference = data[data["month"] <= 3]
    model = new_model().fit(prepare(reference), reference["default"])
    rows = []
    for column in COHORTS + ["region", "device"]:
        for value in sorted(data[column].unique()):
            before = shap_share(model, prepare(reference[reference[column] == value]))
            now = data[(data["month"] == 12) & (data[column] == value)]
            after = shap_share(model, prepare(now))
            rows += [{"cohort": f"{column}: {value}", "feature": f, "baseline": before[f],
                      "month_12": after[f], "change": after[f] - before[f]}
                     for f in before.index]
    pd.DataFrame(rows).to_csv(OUT / f"{name}_shap_cohorts.csv", index=False)

def score(log, truth):
    """Detection month, delay and false alarms for one scenario."""
    changed = log["month"].between(*truth) if truth else log["month"] < 0
    start = truth[0] if truth else None
    seen = log[log["confirmed_alert"] & (log["month"] >= start)] if truth else log.iloc[0:0]
    first = int(seen["month"].iloc[0]) if len(seen) else None
    return {"change_starts": start, "first_confirmed": first,
            "delay_months": first - start if first else None,
            "quiet_months": int((~changed).sum()),
            "false_confirmed": int((log["confirmed_alert"] & ~changed).sum()),
            "breaches_held_back": int(log["held_back"].sum()),
            "final_decision": log["decision"].iloc[-1]}

def main():
    rows = []
    for name in NAMES:
        rows.append({"scenario": name, **score(alert_log(name), TRUTH[name])})
        shap_by_cohort(name)
    card = pd.DataFrame(rows).astype({"change_starts": "Int64", "first_confirmed": "Int64",
                                      "delay_months": "Int64"})
    card.to_csv(ROOT / "reports" / "scorecard.csv", index=False)
    print(card.drop(columns="final_decision").to_string(index=False))

if __name__ == "__main__":
    main()
