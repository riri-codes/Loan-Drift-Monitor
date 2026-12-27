# AI-assisted: generated with Claude
"""Explain why defaults changed in a chosen month."""
import sys
from pathlib import Path
import pandas as pd
from src.concept_drift import FEATURES, prepare
from src.covariate_shift import small_model
from src.data_drift import psi

def split_change(ref_expected, ref_actual, expected, actual):
    """Split the change in default rate into a data part and a concept part."""
    data_part = expected - ref_expected
    concept_part = (actual - expected) - (ref_actual - ref_expected)
    return data_part, concept_part

def main(month):
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "data" / "loans_monthly.csv")
    train = data[data["month"] <= 3]
    reference = data[data["month"].between(4, 6)].copy()  # healthy, unseen months
    current = data[data["month"] == month].copy()
    model = small_model().fit(prepare(train), train["default"])
    for part in (reference, current):
        part["expected"] = model.predict_proba(prepare(part))[:, 1]

    data_part, concept_part = split_change(
        reference["expected"].mean(), reference["default"].mean(),
        current["expected"].mean(), current["default"].mean())

    # Which feature explains the data part? Swap in one new feature at a time.
    rows = []
    for name in FEATURES:
        swapped = reference[FEATURES].copy()
        swapped[name] = current[name].sample(len(swapped), replace=True,
                                             random_state=42).to_numpy()
        effect = (model.predict_proba(prepare(swapped))[:, 1].mean()
                  - reference["expected"].mean())
        rows.append({"feature": name, "psi": psi(reference[name], current[name]),
                     "risk_effect": effect})
    features = pd.DataFrame(rows).sort_values("risk_effect", ascending=False)

    # Which groups are defaulting more than the model expects?
    for part in (reference, current):
        part["loan_to_income"] = pd.cut(part["loan_amount"] / part["annual_income"],
                                        [0, 0.4, 0.7, float("inf")],
                                        labels=["low", "medium", "high"])
    groups = []
    for column in ["employment_type", "loan_to_income"]:
        for value, rows_ in current.groupby(column, observed=True):
            groups.append({"group": f"{column}: {value}", "applicants": len(rows_),
                           "actual": rows_["default"].mean(),
                           "expected": rows_["expected"].mean()})
    groups = pd.DataFrame(groups)
    groups["gap"] = groups["actual"] - groups["expected"]
    groups = groups.sort_values("gap", ascending=False)

    features.to_csv(root / "reports" / f"root_cause_features_{month}.csv", index=False)
    groups.to_csv(root / "reports" / f"root_cause_groups_{month}.csv", index=False)
    print(f"Month {month} compared with months 4-6")
    print(f"Change from applicants (data):  {data_part:+.1%}")
    print(f"Change from behaviour (concept): {concept_part:+.1%}")
    print("\n", features.round(3).to_string(index=False))
    print("\n", groups.round(3).to_string(index=False))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
