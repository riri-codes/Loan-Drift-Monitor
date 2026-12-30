# AI-assisted: generated with Claude
"""Drift forensics dashboard. Run: streamlit run dashboard.py"""
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import tab_concept
import tab_data
import tab_dossier

ROOT = Path(__file__).parent
RUNS = ROOT / "reports" / "runs"
NAMES = ["no_drift", "sudden", "gradual", "seasonal", "behaviour_only",
         "mobile_failure", "data_bug"]
BLUE, GREY, AMBER, RED = "#0f7b8a", "#7a8591", "#e69f00", "#d1495b"

st.set_page_config(page_title="Drift forensics", layout="wide")
st.title("Model drift forensics")

# ---------- control bar ----------
c1, c2, c3, c4, c5 = st.columns([2, 2, 2, 2, 1])
name = c1.selectbox("Scenario", NAMES)
month = c2.slider("View as of month", 4, 12, 12)
matured = c3.toggle("Matured labels only", True,
                    help="Outcomes arrive 3 months late. Off shows the simulated future.")

if c5.button("Re-run", help="Recalculate this scenario"):
    steps = [["src.monitor", name], ["src.slices", name], ["src.gate", name],
             ["src.dossier"], ["src.extras"]]
    with st.spinner("Running the pipeline (about a minute or more)..."):
        for step in steps:
            done = subprocess.run([sys.executable, "-m", *step], cwd=ROOT,
                                  capture_output=True, text=True)
            if done.returncode:
                st.error(done.stderr[-1500:])
                st.stop()


def read(kind):
    return pd.read_csv(RUNS / f"{name}_{kind}.csv")


months, gates, slices, features = map(read, ["months", "gates", "slices", "features"])
slices["label"] = slices["cohort"] + ": " + slices["value"]
cohort = c4.selectbox("Cohort", ["All"] + sorted(slices["label"].unique()))

gate = gates[gates["month"] == month].iloc[0]
now = months[months["month"] == month].iloc[0]
if gate.action == "NORMAL":
    tier, banner = "Green", st.success
elif gate.action.startswith("WATCH"):
    tier, banner = "Amber", st.warning
else:
    tier, banner = "Red", st.error
run_time = datetime.fromtimestamp((RUNS / f"{name}_gates.csv").stat().st_mtime)
banner(f"**Month {month}: {gate.action}**  (last run {run_time:%d %b %Y, %H:%M})")
if now.contract == "FAIL":
    st.error(f"Data contract failed: {now.problems}. Do not trust drift scores.")

# ---------- performance table for the chosen cohort ----------
if cohort == "All":
    by_channel = slices[slices["cohort"] == "channel"]
    error = (by_channel.assign(w=by_channel["error_rate"] * by_channel["n"])
             .groupby("month")[["w", "n"]].sum())
    perf = months.set_index("month")[["auc", "ece"]].copy()
    perf["gap"] = (months["actual"] - months["expected"]).to_numpy()
    perf["error_rate"] = error["w"] / error["n"]
else:
    perf = slices[slices["label"] == cohort].set_index("month")[
        ["auc", "ece", "gap", "error_rate"]]

last_label = month - 3 if matured else month
shown = perf[perf.index <= last_label]


def chart(title, series, levels=()):
    fig = go.Figure()
    for column, label, colour in series:
        fig.add_trace(go.Scatter(x=shown.index, y=shown[column], name=label,
                                 mode="lines+markers", line_color=colour))
    for value, colour, label in levels:
        fig.add_hline(y=value, line_dash="dash", line_color=colour,
                      annotation_text=label)
    pending_from = max(month - 3, 3) + 0.5
    fig.add_vrect(x0=pending_from, x1=month + 0.5, fillcolor=GREY, opacity=0.15,
                  line_width=0, annotation_text="labels pending",
                  annotation_position="bottom right")
    fig.update_layout(title=title, height=340, xaxis_title="Month",
                      xaxis_range=[3.5, month + 0.5])
    st.plotly_chart(fig)


overview, data_tab, concept_tab, dossier_tab = st.tabs(
    ["Overview", "Data and input drift", "Concept, SHAP and slices",
     "Dossier and retrain gate"])

with overview:
    a, b, c, d, e = st.columns(5)
    if len(shown):
        a.metric(f"ROC-AUC (month {shown.index[-1]})", f"{shown['auc'].iloc[-1]:.3f}")
        b.metric("Error rate", f"{shown['error_rate'].iloc[-1]:.1%}")
    else:
        a.metric("ROC-AUC", "Pending labels")
        b.metric("Error rate", "Pending labels")
    c.metric("Old-vs-new AUC", f"{now.shift_auc:.2f}")
    d.metric("Alert tier", tier)
    e.metric("Retrain gate", gate.action.split(":")[0])

    left, right = st.columns(2)
    with left:
        chart("Actual minus predicted default rate", [("gap", "gap", BLUE)],
              [(0.02, AMBER, "warning +0.02"), (0.05, RED, "critical +0.05")])
    with right:
        chart("Error rate and calibration error",
              [("error_rate", "error rate", BLUE), ("ece", "ECE", GREY)])

    drifted = features[(features["month"] == month) & (features["status"] != "Green")]
    drifted = drifted.sort_values("psi", ascending=False)["feature"].head(3).tolist()
    where = gate.cohorts if isinstance(gate.cohorts, str) else "none"
    st.subheader("Forensic verdict")
    st.info(
        f"**Inputs:** {', '.join(drifted) if drifted else 'no feature has drifted'}.  \n"
        f"**Cohorts with repeated errors (known outcomes):** {where}.  \n"
        f"**Decision:** {gate.action}.  \n"
        "Retraining is allowed only with clean data, a sustained outcome problem "
        "and a candidate that passes every check, then human approval.")

with data_tab:
    tab_data.render(name, month, cohort, months, features)

with concept_tab:
    tab_concept.render(name, month, last_label, cohort, months, features, slices)

with dossier_tab:
    tab_dossier.render(name, month, gates, months)
