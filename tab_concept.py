# AI-assisted: generated with Claude
"""Dashboard tab: shift trend, SHAP comparison and cohort slices."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

RUNS = Path(__file__).parent / "reports" / "runs"

def render(name, month, last_label, cohort, months, features, slices):
    st.subheader("1. Domain classifier trend (old vs new applicants)")
    fig = px.line(months[months["month"] <= month], x="month", y="shift_auc", markers=True)
    for value, colour, label in [(0.50, "#7a8591", "0.50 no difference"),
                                 (0.55, "#e69f00", "warning 0.55"),
                                 (0.65, "#d1495b", "critical 0.65")]:
        fig.add_hline(y=value, line_dash="dash", line_color=colour, annotation_text=label)
    fig.update_yaxes(range=[0.45, 0.9])
    st.plotly_chart(fig)

    st.subheader("2. SHAP: baseline vs current")
    now = features[(features["month"] == month) & features["shap_now"].notna()]
    now = now.sort_values("shap_ref", ascending=False)
    st.plotly_chart(px.bar(now, x="feature", y=["shap_ref", "shap_now"], barmode="group",
                           color_discrete_sequence=["#7a8591", "#0f7b8a"],
                           labels={"value": "share of influence", "variable": ""}))
    if cohort != "All":
        shap = pd.read_csv(RUNS / f"{name}_shap_cohorts.csv")
        shap = shap[shap["cohort"] == cohort].sort_values("baseline", ascending=False)
        st.plotly_chart(px.bar(shap, x="feature", y=["baseline", "month_12"],
                               barmode="group", title=f"{cohort}: baseline vs month 12",
                               color_discrete_sequence=["#7a8591", "#0f7b8a"]))
    st.caption("SHAP shows what the model relies on. It cannot show that repayment "
               "behaviour changed.")

    st.subheader("3. Cohort heatmap")
    titles = {"gap": "Actual minus predicted default", "error_rate": "Error rate",
              "max_psi": "Input drift (highest PSI)"}
    metric = st.radio("Show", list(titles), format_func=titles.get, horizontal=True)
    limit = month if metric == "max_psi" else last_label  # inputs need no outcomes
    shown = slices[slices["month"] <= limit]
    if shown.empty:
        st.info("Outcomes are still pending for these months.")
        return
    table = shown.pivot(index="label", columns="month", values=metric)
    scale = {"gap": dict(color_continuous_scale="RdBu_r", zmin=-0.15, zmax=0.15),
             "error_rate": dict(color_continuous_scale="OrRd", zmin=0),
             "max_psi": dict(color_continuous_scale="OrRd", zmin=0, zmax=0.4)}[metric]
    heat = px.imshow(table, text_auto=".2f", aspect="auto", **scale)
    heat.update_layout(height=600)
    st.plotly_chart(heat)

    st.subheader(f"4. Cohort table (month {limit})")
    columns = ["label", "n", "max_psi", "top_shap"]
    if limit <= last_label:
        columns += ["gap", "error_rate", "ece", "status"]
    st.dataframe(shown[shown["month"] == limit][columns], hide_index=True)
