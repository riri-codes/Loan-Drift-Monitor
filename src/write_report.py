# AI-assisted: generated with Claude
"""Build the investigation report from the saved results."""
import pandas as pd
from src.monitor import OUT, ROOT

def table(df):
    rows = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    for values in df.astype(object).where(df.notna(), "-").itertuples(index=False):
        rows.append("| " + " | ".join(str(v) for v in values) + " |")
    return "\n".join(rows)

card = pd.read_csv(ROOT / "reports" / "scorecard.csv")
for column in ["change_starts", "first_confirmed", "delay_months"]:
    card[column] = card[column].astype("Int64")
decisions = card[["scenario", "final_decision"]]
results = card.drop(columns="final_decision")
results.columns = ["Scenario", "Change starts", "Confirmed", "Delay", "Quiet months",
                   "False alerts", "Held back"]

cases = []
for name in card["scenario"]:
    text = (ROOT / "docs" / "dossiers" / f"{name}.md").read_text()
    cases.append(text.replace("\n## ", "\n#### ").replace("# Case file", "### Case file", 1))

report = f"""# AI Model Drift Detection Investigation

## 1. Summary
This project monitors a loan default model for drift, investigates the cause and decides
whether to retrain. It was tested on seven simulated scenarios. All data is synthetic, so
the results show how the system behaves and are not findings about a real lender.

## 2. Framework and architecture
Monthly applications pass through these steps: data contract, input drift, performance and
calibration, cohort slices, alert rule, retrain gate, case file. Months 1-3 train the model
and form the baseline. Outcomes are assumed to arrive 3 months late.

## 3. Methods and alert levels
| Check | Method | Warning | Critical |
|---|---|---|---|
| Feature drift | PSI (with KS or chi-square p-value) | 0.10 | 0.25 |
| Covariate shift | Old-vs-new classifier AUC | 0.55 | 0.65 |
| Performance | Actual minus predicted default rate | 0.02 | 0.05 |
| Calibration | Rise in ECE over month 4 | 0.02 | 0.05 |

The alert rule uses the data contract, the old-vs-new AUC, and known outcomes overall and
by channel, tier and job type. PSI and calibration are shown for investigation and do not
trigger alerts on their own. An alert needs 2 breaches in 3 months. A data contract
failure holds retraining at once.

## 4. Scenario results
{table(results)}

Delay is in months. Behaviour changes take longest because they can only be seen in
outcomes. The seasonal scenario raised one alert after the season had ended.

### Final decisions at month 12
{table(decisions)}

## 5. Root cause analysis
A separate first-version analysis (src/root_cause.py, simpler data) split the month 12
rise in defaults into about 9 points from changed applicants and 24 points from changed
behaviour. Income and loan amount were the largest data causes. Applicants with large loans
compared with income defaulted far more than predicted. The split explains the model's
predictions and does not prove real-world cause.

## 6. Retraining policy
Do not retrain for a data fault, a one-off breach or input drift alone. A candidate model
must beat the current one overall, be no worse in any cohort, and predict every cohort
within 5 points. It then needs human approval.

## 7. Figures
![Mobile failure slices](../reports/runs/mobile_failure_slices.png)

![Behaviour change reliability](../reports/runs/behaviour_only_reliability.png)

## 8. Limitations
- Data is synthetic and the changes were planted by design.
- The scorecard uses one random seed.
- Thresholds are choices made for this project and need testing on real data.
- SHAP cannot detect a change in repayment behaviour.
- The data contract cannot catch every pipeline fault.
- Cohort checks cover many groups, so some red flags can occur by chance.

## 9. Recommendations
1. Run the data contract before any drift test.
2. Use input drift as an early warning and confirm with outcomes.
3. Investigate the affected cohort before retraining.
4. Test on real data with several seeds or time periods before use.

## 10. Case files
{chr(10).join(cases)}

## AI assistance
Claude (Anthropic) was used to generate much of the code and the draft of this report.
The author ran the pipeline and is responsible for the final content.
"""
(ROOT / "docs" / "investigation_report.md").write_text(report)
print("Saved docs/investigation_report.md")
