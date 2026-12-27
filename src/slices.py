# AI-assisted: generated with Claude
"""Slice forensics: which cohort is failing, and what drives its predictions?"""
import sys
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import roc_auc_score
import pandas as pd
from src.monitor import OUT, ece, new_model, prepare, psi, shap_share
from src.scenarios import NAMES, build

COHORTS = ["channel", "region", "device", "tier", "employment_type"]
DRIFT = ["annual_income", "loan_amount", "credit_utilization"]

def flag(change, noise, size):
    """Red only if the gap grew a lot AND is unlikely to be chance."""
    if size < 200:
        return "Too small"
    if change > 0.05 and change > 3 * noise:
        return "Red"
    return "Amber" if change > 0.02 and change > 2 * noise else "Green"

def run(name):
    data = build(name)
    reference = data[data["month"] <= 3]
    model = new_model().fit(prepare(reference), reference["default"])
    data = data.assign(p=model.predict_proba(prepare(data))[:, 1])
    healthy = data[data["month"].between(4, 6)]
    rows = []
    for column in COHORTS:
        for value in sorted(data[column].unique()):
            base = healthy[healthy[column] == value]
            base_gap = base["default"].mean() - base["p"].mean()
            ref = reference[reference[column] == value]
            for month in range(4, 13):
                s = data[(data["month"] == month) & (data[column] == value)]
                gap = s["default"].mean() - s["p"].mean()
                noise = np.sqrt((s["p"] * (1 - s["p"])).mean() * (1 / len(s) + 1 / len(base)))
                rows.append({
                    "month": month, "cohort": column, "value": value, "n": len(s),
                    "auc": roc_auc_score(s["default"], s["p"]),
                    "error_rate": ((s["p"] >= 0.5) != s["default"]).mean(),
                    "gap": gap, "ece": ece(s["default"], s["p"]),
                    "max_psi": max(psi(ref[f], s[f]) for f in DRIFT),
                    "top_shap": shap_share(model, prepare(s)).idxmax(),
                    "status": flag(gap - base_gap, noise, len(s))})
    result = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT / f"{name}_slices.csv", index=False)

    table = result.assign(label=result["cohort"] + ": " + result["value"])
    table = table.pivot(index="label", columns="month", values="gap")
    fig, axis = plt.subplots(figsize=(9, 7))
    image = axis.imshow(table, cmap="RdBu_r", vmin=-0.15, vmax=0.15, aspect="auto")
    axis.set_xticks(range(len(table.columns)), table.columns)
    axis.set_yticks(range(len(table.index)), table.index)
    for i, j in np.ndindex(table.shape):
        axis.text(j, i, f"{table.iloc[i, j]:+.0%}", ha="center", va="center", fontsize=7)
    axis.set_title(f"Actual minus predicted default rate: {name}")
    fig.colorbar(image)
    fig.savefig(OUT / f"{name}_slices.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return result

if __name__ == "__main__":
    for name in sys.argv[1:] or NAMES:
        result = run(name)
        red = result[result["status"] == "Red"]
        where = red.groupby(["cohort", "value"]).size().to_dict()
        print(f"{name}: {len(red)} red cohort-months {where if len(where) <= 6 else ''}")
