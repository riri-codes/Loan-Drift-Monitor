# AI-assisted: generated with Claude
"""Create 12 months of synthetic loan data. Changes are planted from month 7."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 5000  # applicants per month
months = []

for month in range(1, 13):
    stress = max(0, month - 6) / 6  # 0 until month 6, then rises to 1
    income = rng.lognormal(12.9, 0.5, N) * (1 - 0.30 * stress)        # job losses
    loan = rng.lognormal(12.0, 0.5, N) * (1 + 0.35 * stress)          # inflation
    score = (300 + 600 * rng.beta(5, 2, N)).round()
    age = rng.integers(21, 66, N)
    existing = rng.poisson(1.0 + 0.6 * stress, N)
    shares = np.array([0.60, 0.20, 0.12, 0.08]) + stress * np.array([-0.15, 0, 0.08, 0.07])
    job = rng.choice(["Salaried", "Self-Employed", "Gig", "Informal"], N, p=shares)

    logit = (-2.2 - 0.008 * (score - 730) + 1.2 * (loan / income - 0.45)
             + 0.25 * (existing - 1) + 0.5 * np.isin(job, ["Gig", "Informal"]))
    if month >= 9:  # interest rates rise: the same borrower now defaults more often
        logit += 0.3 + 2.0 * np.clip(loan / income - 0.4, 0, 1)
    default = (rng.random(N) < 1 / (1 + np.exp(-logit))).astype(int)

    months.append(pd.DataFrame({
        "month": month, "age": age, "annual_income": income.round(-3),
        "loan_amount": loan.round(-3), "credit_score": score,
        "existing_loans": existing, "employment_type": job, "default": default}))

data = pd.concat(months, ignore_index=True)
path = Path(__file__).resolve().parents[1] / "data" / "loans_monthly.csv"
data.to_csv(path, index=False)
print(data.groupby("month")[["annual_income", "loan_amount", "default"]].mean().round(3))
