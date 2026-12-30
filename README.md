# AI Model Drift Detection Investigation

Monitors a loan default model, finds out why it degrades, and decides whether to retrain.
All data is synthetic, with changes planted on purpose.

## What it does
- Checks a data contract before any drift test
- Measures data drift (PSI, KS, chi-square), covariate shift and SHAP importance
- Tracks performance and calibration, with outcomes arriving 3 months late
- Compares cohorts, and raises an alert after 2 breaches in 3 months
- Gates retraining and writes a case file for each scenario

## Run (Python 3.12)
    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    bash run_all.sh
    python -m streamlit run dashboard.py

## Scenarios and results (one random seed)
| Scenario | Months until confirmed alert |
|---|---|
| No drift | no alert, no false alarm |
| Data bug | 0 |
| Sudden, seasonal | 1 |
| Gradual | 3 |
| Behaviour only, Mobile failure | 4 |

The seasonal scenario raised one alert after the season had ended.

## Where things are
- `src/`: pipeline code. `tests/`: automated tests
- `docs/`: design, data contract and case files
- `reports/`: results and charts
- Root cause analysis is in `src/root_cause.py`. It and other first versions of the
  checks use the simpler data from `src/generate_data.py`.

## Limitations
Synthetic data, one seed for the scorecard, and alert thresholds chosen for this project.
SHAP cannot detect a change in repayment behaviour. A candidate model always needs
human approval.

## AI assistance
Claude (Anthropic) was used to generate much of the code and drafts of the documentation.
I ran the pipeline and am responsible for the final content.
