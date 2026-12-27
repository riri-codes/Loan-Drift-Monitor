# AI-assisted: generated with Claude
"""Alert rule (2 breaches in 3 months) and the retrain / do-not-retrain gate."""
import sys
import pandas as pd
from sklearn.metrics import brier_score_loss
from src.monitor import OUT, new_model, prepare
from src.scenarios import NAMES, build

DELAY, K, N = 3, 2, 3
COHORTS = ["channel", "tier", "employment_type"]

def sustained(flags):
    """True when at least K of the last N entries are breaches."""
    return sum(flags[-N:]) >= K

def decide(contract_ok, input_flags, outcome_sustained, outcome_flag):
    if not contract_ok:
        return "HOLD: data fault, do not retrain"
    if outcome_sustained:
        return "CHECK CANDIDATE"
    if sustained(input_flags):
        return "INVESTIGATE: sustained input drift"
    if input_flags[-1] or outcome_flag:
        return "WATCH: one-off breach, do not retrain"
    return "NORMAL"

def candidate_checks(data, bad_months, t):
    """Compare models using only outcomes known at month t."""
    test_month = t - DELAY
    old = data[data["month"] <= 3]
    new = data[data["month"].between(test_month - 2, test_month - 1)
               & ~data["month"].isin(bad_months)]
    test = data[data["month"] == test_month]
    p = {}
    for name, train in [("old", old), ("new", new)]:
        model = new_model().fit(prepare(train), train["default"])
        p[name] = pd.Series(model.predict_proba(prepare(test))[:, 1], index=test.index)
    y = test["default"]
    worse, off = [], []
    for column in COHORTS:
        for value, s in test.groupby(column):
            i = s.index
            if brier_score_loss(y[i], p["new"][i]) > brier_score_loss(y[i], p["old"][i]) + 0.005:
                worse.append(value)
            if abs(y[i].mean() - p["new"][i].mean()) > 0.05:
                off.append(value)
    return {"better overall": brier_score_loss(y, p["new"]) < brier_score_loss(y, p["old"]),
            "no cohort worse": not worse,
            "overall calibration within 5 points": abs(y.mean() - p["new"].mean()) <= 0.05,
            "every cohort within 5 points": not off}

def run(name):
    data = build(name)
    months = pd.read_csv(OUT / f"{name}_months.csv").set_index("month")
    slices = pd.read_csv(OUT / f"{name}_slices.csv")
    slices = slices[slices["cohort"].isin(COHORTS)]
    bad = months[months["contract"] == "FAIL"].index.tolist()
    inputs, rows, checklist = [], [], []
    for t in range(4, 13):
        now = months.loc[t]
        inputs.append(now["shift_status"] == "Red")
        outcome_flag, outcome_sustained, where = False, False, []
        known = t - DELAY
        if known >= 4:
            recent = [m for m in range(max(4, known - N + 1), known + 1) if m not in bad]
            overall = [months.loc[m, "performance_status"] == "Red" for m in recent]
            red = slices[slices["month"].isin(recent) & (slices["status"] == "Red")]
            counts = red.groupby(["cohort", "value"]).size()
            where = [f"{c}: {v}" for c, v in counts[counts >= K].index]
            outcome_sustained = sum(overall) >= K or bool(where)
            outcome_flag = any(overall) or not red.empty
        action = decide(t not in bad, inputs, outcome_sustained, outcome_flag)
        if action == "CHECK CANDIDATE":
            result = candidate_checks(data, bad, t)
            checklist += [{"month": t, "check": k, "passed": v} for k, v in result.items()]
            action = ("CANDIDATE READY: needs human approval" if all(result.values())
                      else "HOLD: candidate failed checks")
        rows.append({"month": t, "action": action, "outcomes_known_up_to": max(known, 0),
                     "cohorts": ", ".join(where)})
    gates = pd.DataFrame(rows)
    gates.to_csv(OUT / f"{name}_gates.csv", index=False)
    pd.DataFrame(checklist, columns=["month", "check", "passed"]).to_csv(
        OUT / f"{name}_checklist.csv", index=False)
    return gates

if __name__ == "__main__":
    for name in sys.argv[1:] or NAMES:
        print(f"\n== {name}")
        print(run(name)[["month", "action"]].to_string(index=False))
