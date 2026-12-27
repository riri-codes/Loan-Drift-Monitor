# AI-assisted: generated with Claude
"""Check a month of data against the contract BEFORE any drift test."""
from pathlib import Path
import pandas as pd

RANGES = {"age": (18, 100), "annual_income": (10_000, 1e8), "loan_amount": (1_000, 1e8),
          "credit_utilization": (0, 1.5), "credit_score": (300, 900),
          "existing_loans": (0, 30), "latency_ms": (0, 60_000),
          "income_verified": (0, 1), "default": (0, 1), "month": (1, 12),
          "account_age_days": (0, 30_000)}
CATEGORIES = {"employment_type": {"Salaried", "Self-Employed", "Gig", "Informal"},
              "channel": {"Mobile", "Web", "Branch"},
              "region": {"North", "South", "East", "West"},
              "device": {"Android", "iOS", "Desktop", "Branch terminal"},
              "tier": {"A", "B", "C"}}
TEXT = ["application_id", "application_date"]
COLUMNS = set(RANGES) | set(CATEGORIES) | set(TEXT)
MAY_BE_NULL = {"annual_income", "credit_utilization", "account_age_days",
               "credit_score", "latency_ms"}

def check(df, reference):
    """Return a list of problems. An empty list means the month passes."""
    problems = [f"missing column: {c}" for c in sorted(COLUMNS - set(df.columns))]
    problems += [f"unexpected column: {c}" for c in sorted(set(df.columns) - COLUMNS)]
    if problems:
        return problems  # pipeline changed, so stop here
    for c in sorted(COLUMNS):
        limit = 0.01 if c in MAY_BE_NULL else 0
        if df[c].isna().mean() > limit:
            problems.append(f"too many nulls: {c} (possible broken join)")
    if df["application_id"].duplicated().any():
        problems.append("duplicate application_id")
    for c, (low, high) in RANGES.items():
        if not pd.api.types.is_numeric_dtype(df[c]):
            problems.append(f"wrong type: {c}")
        elif not df[c].dropna().between(low, high).all():
            problems.append(f"out of range: {c}")
    for c, allowed in CATEGORIES.items():
        if not set(df[c].dropna()) <= allowed:
            problems.append(f"unknown category: {c}")
    if problems:
        return problems
    if (df["account_age_days"] > (df["age"] - 18) * 365).any():
        problems.append("account older than the applicant allows")
    dates = pd.to_datetime(df["application_date"], errors="coerce")
    if dates.isna().any() or (dates.dt.month != df["month"]).any():
        problems.append("application_date does not match the month")
    for c in ["annual_income", "loan_amount", "latency_ms"]:
        ratio = df[c].median() / reference[c].median()
        if ratio > 5 or ratio < 0.2:
            problems.append(f"possible unit change: {c}")
    return problems

def main():
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "data" / "applications.csv")
    reference = data[data["month"] <= 3]
    rows = []
    for month, part in data.groupby("month"):
        found = check(part, reference)
        rows.append({"month": month, "result": "FAIL" if found else "PASS",
                     "problems": "; ".join(found)})
    result = pd.DataFrame(rows)
    (root / "reports").mkdir(exist_ok=True)
    result.to_csv(root / "reports" / "data_contract.csv", index=False)
    print(result.to_string(index=False))

if __name__ == "__main__":
    main()
