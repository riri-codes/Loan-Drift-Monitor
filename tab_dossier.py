# AI-assisted: generated with Claude
"""Dashboard tab: alert history, retrain checklist and case file."""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
RUNS = ROOT / "reports" / "runs"

def render(name, month, gates, months):
    st.subheader("1. Alert history (an alert needs 2 breaches in 3 months)")
    log = pd.read_csv(RUNS / f"{name}_alert_log.csv")
    log = log[log["month"] <= month]
    a, b, c = st.columns(3)
    a.metric("Months with a raw breach", int(log["raw_breach"].sum()))
    b.metric("Confirmed alerts", int(log["confirmed_alert"].sum()))
    c.metric("Breaches held back", int(log["held_back"].sum()))
    st.dataframe(log, hide_index=True)

    st.subheader("2. Retrain or do not retrain?")
    checklist = pd.read_csv(RUNS / f"{name}_checklist.csv")
    checklist = checklist[checklist["month"] == month]
    data_ok = months.loc[months["month"] == month, "contract"].iloc[0] == "PASS"
    tried = not checklist.empty
    rows = [("Data integrity OK", "PASS" if data_ok else "FAIL"),
            ("Sustained problem in known outcomes",
             "PASS" if tried else "NOT MET" if data_ok else "NOT CHECKED")]
    if tried:
        rows += [(f"Candidate: {r.check}", "PASS" if r.passed else "FAIL")
                 for r in checklist.itertuples()]
    else:
        rows.append(("Candidate compared with current model", "NOT RUN"))
    st.dataframe(pd.DataFrame(rows, columns=["criterion", "result"]), hide_index=True)
    st.info(f"Decision for month {month}: "
            f"{gates.loc[gates['month'] == month, 'action'].iloc[0]}")
    st.markdown("**Do not retrain** for a data fault, a one-off breach, input drift "
                "alone, or a candidate that fails any check. A passing candidate still "
                "needs human approval.")

    st.subheader("3. Case file")
    report = (ROOT / "docs" / "dossiers" / f"{name}.md").read_text()
    st.caption("The case file covers the whole 12-month replay, not only the month above.")
    st.download_button("Download case file", report, f"case_{name}.md")
    with st.container(border=True):
        st.markdown(report)

    st.subheader("4. Validation scorecard (all scenarios, one random seed)")
    st.dataframe(pd.read_csv(ROOT / "reports" / "scorecard.csv"), hide_index=True)
