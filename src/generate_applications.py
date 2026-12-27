# AI-assisted: generated with Claude
"""Monthly loan applications that follow docs/data_contract.md."""
from pathlib import Path
import numpy as np
import pandas as pd

def make_month(rng, month, stress=0.0, behaviour=0.0, n=5000):
    """One month. stress = applicants change; behaviour = repayment changes."""
    age = rng.integers(21, 66, n)
    income = (rng.lognormal(12.9, 0.5, n) * (1 - 0.30 * stress)).clip(10_000, 1e8)
    loan = rng.lognormal(12.0, 0.5, n) * (1 + 0.35 * stress)
    used = (rng.beta(2, 4, n) + 0.15 * stress).clip(0, 1.5)
    account = (rng.beta(1.5, 3, n) * (age - 18) * 365).astype(int)
    score = (300 + 600 * rng.beta(5, 2, n)).round().astype(int)
    existing = rng.poisson(1.0 + 0.6 * stress, n)
    shares = np.array([0.60, 0.20, 0.12, 0.08]) + stress * np.array([-0.15, 0, 0.08, 0.07])
    job = rng.choice(["Salaried", "Self-Employed", "Gig", "Informal"], n, p=shares)
    channel = rng.choice(["Mobile", "Web", "Branch"], n, p=[0.50, 0.35, 0.15])
    device = np.where(channel == "Mobile", rng.choice(["Android", "iOS"], n, p=[0.8, 0.2]),
                      np.where(channel == "Web", "Desktop", "Branch terminal"))
    logit = (-2.4 - 0.008 * (score - 730) + 1.2 * (loan / income - 0.45)
             + 1.5 * (used - 0.33) + 0.25 * (existing - 1)
             + 0.5 * np.isin(job, ["Gig", "Informal"])
             + behaviour * (0.3 + 2.0 * np.clip(loan / income - 0.4, 0, 1)))
    start = pd.Timestamp(2025, month, 1)
    return pd.DataFrame({
        "application_id": [f"APP-{month:02d}-{i:05d}" for i in range(n)],
        "application_date": start + pd.to_timedelta(rng.integers(0, 28, n), unit="D"),
        "month": month, "age": age, "annual_income": income.round(-2),
        "loan_amount": loan.round(-3), "credit_utilization": used.round(3),
        "account_age_days": account, "credit_score": score, "existing_loans": existing,
        "employment_type": job, "channel": channel, "device": device,
        "region": rng.choice(["North", "South", "East", "West"], n),
        "tier": np.select([score >= 750, score >= 650], ["A", "B"], "C"),
        "income_verified": rng.binomial(1, 0.85 - 0.2 * stress, n),
        "latency_ms": rng.lognormal(4.8, 0.3, n).round(1),
        "default": (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)})

def main():
    rng = np.random.default_rng(42)
    months = [make_month(rng, m, stress=max(0, m - 6) / 6, behaviour=float(m >= 9))
              for m in range(1, 13)]
    data = pd.concat(months, ignore_index=True)
    path = Path(__file__).resolve().parents[1] / "data" / "applications.csv"
    data.to_csv(path, index=False)
    print("Rows, columns:", data.shape)
    print("Unique IDs:", data["application_id"].is_unique)
    print("Accounts older than allowed:",
          int((data["account_age_days"] > (data["age"] - 18) * 365).sum()))
    print(data.groupby("month")[["annual_income", "credit_utilization", "default"]]
          .mean().round(3))

if __name__ == "__main__":
    main()
