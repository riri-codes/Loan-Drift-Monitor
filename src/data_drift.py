# AI-assisted: generated with Claude
"""Detect whether applicants have changed compared with the reference months."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, ks_2samp

def psi(reference, current, bins=10):
    """Population Stability Index: bigger means more change."""
    reference, current = pd.Series(reference), pd.Series(current)
    if pd.api.types.is_numeric_dtype(reference) and reference.nunique() > bins:
        edges = np.unique(reference.quantile(np.linspace(0, 1, bins + 1)).to_numpy())
        edges[0], edges[-1] = -np.inf, np.inf
        reference, current = pd.cut(reference, edges), pd.cut(current, edges)
    a = reference.value_counts(normalize=True)
    b = current.value_counts(normalize=True)
    a, b = a.align(b, fill_value=0)
    a, b = a.clip(lower=1e-4), b.clip(lower=1e-4)  # avoid division by zero
    return float(((b - a) * np.log(b / a)).sum())

def status(value):
    """Turn a PSI value into an alert colour."""
    if value > 0.25:
        return "Red"
    return "Amber" if value >= 0.10 else "Green"

def main():
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "data" / "loans_monthly.csv")
    reference = data[data["month"] <= 3]
    numbers = ["age", "annual_income", "loan_amount", "credit_score", "existing_loans"]
    rows = []
    for month in range(4, 13):
        current = data[data["month"] == month]
        for name in numbers + ["employment_type"]:
            if name in numbers:
                test, p = "KS", ks_2samp(reference[name], current[name]).pvalue
            else:
                counts = pd.concat([reference[name].value_counts(),
                                    current[name].value_counts()], axis=1).fillna(0)
                test, p = "chi-square", chi2_contingency(counts)[1]
            value = psi(reference[name], current[name])
            rows.append({"month": month, "feature": name, "psi": value,
                         "test": test, "p_value": p, "status": status(value)})

    result = pd.DataFrame(rows)
    result.to_csv(root / "reports" / "data_drift.csv", index=False)
    table = result.pivot(index="month", columns="feature", values="psi")
    print("\nPSI by month\n", table.round(3).to_string())

    table.plot(marker="o", figsize=(10, 5))
    plt.axhline(0.10, color="orange", linestyle="--")
    plt.axhline(0.25, color="red", linestyle="--")
    plt.title("Data drift by month (PSI against months 1-3)")
    plt.ylabel("PSI")
    plt.savefig(root / "reports" / "data_drift.png", dpi=150, bbox_inches="tight")

if __name__ == "__main__":
    main()
