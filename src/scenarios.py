# AI-assisted: generated with Claude
"""Seven replayable 12-month scenarios."""
from pathlib import Path
import numpy as np
import pandas as pd
from src.data_contract import check
from src.generate_applications import make_month

NAMES = ["no_drift", "sudden", "gradual", "seasonal", "behaviour_only",
         "mobile_failure", "data_bug"]

def settings(name, month):
    """How much applicants (stress) and repayment (behaviour) change."""
    late = month >= 7
    if name == "sudden":
        return float(late), 0.0
    if name == "gradual":
        return max(0, month - 6) / 6, 0.0
    if name == "seasonal":
        return float(month in (10, 11)), 0.0
    if name == "behaviour_only":
        return 0.0, float(late)
    return 0.0, 0.0

def build(name, seed=42):
    months = []
    for month in range(1, 13):
        stress, behaviour = settings(name, month)
        key = [seed, month]
        data = make_month(np.random.default_rng(key), month, stress, behaviour)
        if name == "mobile_failure" and month >= 7:
            # same applicants, but only Mobile customers repay differently
            changed = make_month(np.random.default_rng(key), month, stress, 1.0)
            mobile = data["channel"] == "Mobile"
            data.loc[mobile, "default"] = changed.loc[mobile, "default"]
        if name == "data_bug" and month >= 8:
            data.loc[data.index[:2000], "annual_income"] /= 1000  # wrong units
            data.loc[data.index[1:101], "application_id"] = data["application_id"].iloc[0]
        months.append(data)
    return pd.concat(months, ignore_index=True)

def main():
    folder = Path(__file__).resolve().parents[1] / "data" / "scenarios"
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in NAMES:
        data = build(name)
        data.to_csv(folder / f"{name}.csv", index=False)
        reference = data[data["month"] <= 3]
        failed = [m for m, part in data.groupby("month") if check(part, reference)]
        later = data[data["month"] >= 10]
        mobile = later[later["channel"] == "Mobile"]
        rows.append({"scenario": name, "contract_failed_months": str(failed),
                     "default_before": data[data["month"] <= 6]["default"].mean(),
                     "default_late": later["default"].mean(),
                     "mobile_late": mobile["default"].mean()})
    print(pd.DataFrame(rows).round(3).to_string(index=False))

if __name__ == "__main__":
    main()
