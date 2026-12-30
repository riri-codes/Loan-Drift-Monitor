# AI-assisted: generated with Claude
"""Dashboard tab: data integrity and input drift."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.data_contract import RANGES
from src.scenarios import build

load = st.cache_data(build)

def contract_table(current, reference, problems):
    """One Pass / Warn / Fail line per type of check, with the evidence."""
    nulls = current.isna().mean().max()
    repeats = int(current["application_id"].duplicated().sum())
    outside = [c for c, (low, high) in RANGES.items()
               if not current[c].dropna().between(low, high).all()]
    ratio = current["annual_income"].median() / reference["annual_income"].median()
    low_share = (current["annual_income"] < 10_000).mean()
    schema = [p for p in problems.split("; ")
              if p.startswith(("missing", "unexpected", "wrong type", "unknown"))]
    rows = [
        ("Schema and categories", "FAIL" if schema else "PASS", "; ".join(schema) or "ok"),
        ("Null rate", "FAIL" if nulls > 0.01 else "WARN" if nulls > 0 else "PASS",
         f"highest {nulls:.1%}"),
        ("Duplicate IDs", "FAIL" if repeats else "PASS", f"{repeats} repeated"),
        ("Ranges", "FAIL" if outside else "PASS", ", ".join(outside) or "ok"),
        ("Income units", "FAIL" if low_share > 0.01 or not 0.2 < ratio < 5 else "PASS",
         f"{low_share:.1%} below 10,000; median ratio {ratio:.2f}"),
    ]
    return pd.DataFrame(rows, columns=["check", "result", "evidence"])

def render(name, month, cohort, months, features):
    data = load(name)
    reference = data[data["month"] <= 3]
    current = data[data["month"] == month]
    row = months[months["month"] == month].iloc[0]
    problems = row["problems"] if isinstance(row["problems"], str) else ""

    st.subheader("1. Data contract (checked before drift)")
    st.dataframe(contract_table(current, reference, problems), hide_index=True)
    if row["contract"] == "FAIL":
        st.error(f"FAILED: {problems}. Fix the data first. Do not retrain.")

    st.subheader("2. Feature drift matrix")
    matrix = features[features["month"] == month].copy()
    matrix["shap_rank"] = matrix["shap_now"].rank(ascending=False).astype("Int64")
    matrix = matrix.sort_values("psi", ascending=False)
    st.dataframe(matrix[["feature", "psi", "p_value", "status", "shap_rank"]],
                 hide_index=True, column_config={
                     "psi": st.column_config.NumberColumn("PSI", format="%.2f"),
                     "p_value": st.column_config.NumberColumn("KS / chi-square p",
                                                              format="%.4f")})
    st.caption("Status uses PSI: warning from 0.10, critical above 0.25. "
               "A blank SHAP rank means the model does not use that feature.")

    st.subheader("3. Distribution inspector")
    feature = st.selectbox("Feature", matrix["feature"])
    both = pd.concat([reference.assign(period="Baseline (months 1-3)"),
                      current.assign(period=f"Month {month}")])
    if cohort != "All":
        column, value = cohort.split(": ")
        both = both[both[column] == value]
    colours = ["#7a8591", "#0f7b8a"]
    st.plotly_chart(px.histogram(both, x=feature, color="period", barmode="overlay",
                                 histnorm="probability", nbins=40,
                                 color_discrete_sequence=colours))

    history = features[(features["feature"] == feature) & (features["month"] <= month)]
    fig = px.line(history, x="month", y="psi", markers=True,
                  title=f"Monthly PSI: {feature} (all applicants)")
    fig.add_hline(y=0.10, line_dash="dash", line_color="#e69f00",
                  annotation_text="warning 0.10")
    fig.add_hline(y=0.25, line_dash="dash", line_color="#d1495b",
                  annotation_text="critical 0.25")
    fig.update_yaxes(range=[0, max(0.3, history["psi"].max() * 1.1)])
    st.plotly_chart(fig)
