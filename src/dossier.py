# AI-assisted: generated with Claude
"""Write a case file for each scenario from the saved evidence."""
import pandas as pd
from src.gate import COHORTS, DELAY, candidate_checks
from src.monitor import OUT, ROOT, new_model, prepare
from src.scenarios import NAMES, build

KNOWN = 12 - DELAY  # newest month with outcomes when the case is closed

def failing_cohorts(data, bad, t):
    """Cohorts the candidate model still predicts badly (more than 5 points off)."""
    test_month = t - DELAY
    train = data[data["month"].between(test_month - 2, test_month - 1)
                 & ~data["month"].isin(bad)]
    test = data[data["month"] == test_month]
    model = new_model().fit(prepare(train), train["default"])
    test = test.assign(gap=test["default"] - model.predict_proba(prepare(test))[:, 1])
    return [f"{c}: {v} ({g:+.1%})" for c in COHORTS
            for v, g in test.groupby(c)["gap"].mean().items() if abs(g) > 0.05]

def verdict_row(name, supported, evidence_for, evidence_against):
    return (f"| {name} | {evidence_for} | {evidence_against} "
            f"| {'**Supported**' if supported else 'Not supported'} |")

def run(name):
    read = lambda kind: pd.read_csv(OUT / f"{name}_{kind}.csv")
    months, features, slices, gates, checklist = map(
        read, ["months", "features", "slices", "gates", "checklist"])
    events = gates[gates["action"] != "NORMAL"]
    lines = [f"# Case file: {name}", ""]
    if events.empty:
        return save(name, lines + ["No incident. Every month was NORMAL."])

    bad = months[months["contract"] == "FAIL"]["month"].tolist()
    valid = months[~months["month"].isin(bad)]
    shifted = valid[valid["shift_status"] == "Red"]["month"].tolist()
    known = valid[valid["month"] <= KNOWN]
    wrong = known[known["performance_status"] == "Red"]["month"].tolist()
    red = slices[(slices["status"] == "Red") & (slices["month"] <= KNOWN)
                 & slices["cohort"].isin(COHORTS) & ~slices["month"].isin(bad)]
    counts = red.groupby(["cohort", "value"]).size()
    cohorts = [f"{c}: {v}" for c, v in counts[counts >= 2].index]
    bad_channels = [c for c in cohorts if c.startswith("channel")]
    local = 0 < len(bad_channels) < 3
    temporary = bool(shifted) and shifted[-1] < 12

    lines += [f"**Opened:** month {events['month'].iloc[0]}  ",
              f"**Final decision (month 12):** {gates['action'].iloc[-1]}", "",
              "## Timeline", "| Month | Decision |", "|---|---|"]
    lines += [f"| {r.month} | {r.action} |" for r in events.itertuples()]

    peak = max(bad or shifted or wrong or [12])
    top = features[features["month"] == peak].sort_values("psi", ascending=False).head(4)
    lines += ["", f"## Affected features (month {peak})",
              "| Feature | PSI | Status |", "|---|---|---|"]
    lines += [f"| {r.feature} | {r.psi:.2f} | {r.status} |" for r in top.itertuples()]
    if top["psi"].max() < 0.10:
        lines.append("\nNo feature drifted, so applicants look unchanged.")
    if bad:
        lines.append("\nThe data failed its contract, so these scores are not trustworthy.")
    lines += ["", "## Affected cohorts",
              ", ".join(cohorts) if cohorts else "No cohort had a repeated red gap."]

    problems = months[months["contract"] == "FAIL"]["problems"]
    gap = (known["actual"] - known["expected"]).abs().max()
    lines += ["", "## Competing hypotheses",
              "| Hypothesis | Evidence for | Evidence against | Verdict |",
              "|---|---|---|---|",
              verdict_row("Data or pipeline fault", bool(bad),
                          problems.iloc[0] if bad else "none",
                          "earlier months pass" if bad else "all contract checks pass"),
              verdict_row("Applicant population changed", bool(shifted),
                          f"red old-vs-new test in months {shifted}" if shifted else "none",
                          "" if shifted else "old-vs-new test stayed below red"),
              verdict_row("Repayment behaviour or model accuracy changed", bool(wrong),
                          f"predictions off in months {wrong}" if wrong else "none",
                          f"largest known gap {gap:.1%}; outcomes known to month {KNOWN}"),
              verdict_row("Failure limited to one channel", local,
                          ", ".join(bad_channels) or "none",
                          "all channels affected" if len(bad_channels) == 3
                          else "other channels stable" if local else "no repeated channel gap"),
              verdict_row("Temporary or seasonal change", temporary,
                          f"inputs returned after month {shifted[-1]}" if temporary else "none",
                          "" if temporary else "no return to normal seen")]

    if not checklist.empty:
        t = int(checklist["month"].max())
        lines += ["", f"## Candidate model checks (month {t})"]
        lines += [f"- {'PASS' if r.passed else 'FAIL'}: {r.check}"
                  for r in checklist[checklist["month"] == t].itertuples()]
        failing = failing_cohorts(build(name), bad, t)
        if failing:
            lines.append(f"\nStill predicted badly: {', '.join(failing)}")

    lines += ["", "## Limits of this case file",
              "Data is simulated. Outcomes arrive 3 months late, so months "
              f"{KNOWN + 1} to 12 cannot yet be judged on repayment."]
    return save(name, lines)

def save(name, lines):
    folder = ROOT / "docs" / "dossiers"
    folder.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines) + "\n"
    (folder / f"{name}.md").write_text(text)
    return text

if __name__ == "__main__":
    for name in NAMES:
        run(name)
        print("case file:", name)
