# AI Model Drift Detection Investigation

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
| Scenario | Change starts | Confirmed | Delay | Quiet months | False alerts | Held back |
|---|---|---|---|---|---|---|
| no_drift | - | - | - | 9 | 0 | 0 |
| sudden | 7 | 8 | 1 | 3 | 0 | 1 |
| gradual | 7 | 10 | 3 | 3 | 0 | 1 |
| seasonal | 10 | 11 | 1 | 7 | 1 | 1 |
| behaviour_only | 7 | 11 | 4 | 3 | 0 | 1 |
| mobile_failure | 7 | 11 | 4 | 3 | 0 | 1 |
| data_bug | 8 | 8 | 0 | 4 | 0 | 0 |

Delay is in months. Behaviour changes take longest because they can only be seen in
outcomes. The seasonal scenario raised one alert after the season had ended.

### Final decisions at month 12
| scenario | final_decision |
|---|---|
| no_drift | NORMAL |
| sudden | INVESTIGATE: sustained input drift |
| gradual | INVESTIGATE: sustained input drift |
| seasonal | INVESTIGATE: sustained input drift |
| behaviour_only | CANDIDATE READY: needs human approval |
| mobile_failure | HOLD: candidate failed checks |
| data_bug | HOLD: data fault, do not retrain |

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
### Case file: no_drift

No incident. Every month was NORMAL.

### Case file: sudden

**Opened:** month 7  
**Final decision (month 12):** INVESTIGATE: sustained input drift

#### Timeline
| Month | Decision |
|---|---|
| 7 | WATCH: one-off breach, do not retrain |
| 8 | INVESTIGATE: sustained input drift |
| 9 | INVESTIGATE: sustained input drift |
| 10 | INVESTIGATE: sustained input drift |
| 11 | INVESTIGATE: sustained input drift |
| 12 | INVESTIGATE: sustained input drift |

#### Affected features (month 12)
| Feature | PSI | Status |
|---|---|---|
| credit_utilization | 1.37 | Red |
| annual_income | 0.47 | Red |
| loan_amount | 0.36 | Red |
| existing_loans | 0.27 | Red |

#### Affected cohorts
No cohort had a repeated red gap.

#### Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | red old-vs-new test in months [7, 8, 9, 10, 11, 12] |  | **Supported** |
| Repayment behaviour or model accuracy changed | none | largest known gap 4.6%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

#### Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.

### Case file: gradual

**Opened:** month 9  
**Final decision (month 12):** INVESTIGATE: sustained input drift

#### Timeline
| Month | Decision |
|---|---|
| 9 | WATCH: one-off breach, do not retrain |
| 10 | INVESTIGATE: sustained input drift |
| 11 | INVESTIGATE: sustained input drift |
| 12 | INVESTIGATE: sustained input drift |

#### Affected features (month 12)
| Feature | PSI | Status |
|---|---|---|
| credit_utilization | 1.37 | Red |
| annual_income | 0.47 | Red |
| loan_amount | 0.36 | Red |
| existing_loans | 0.27 | Red |

#### Affected cohorts
No cohort had a repeated red gap.

#### Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | red old-vs-new test in months [9, 10, 11, 12] |  | **Supported** |
| Repayment behaviour or model accuracy changed | none | largest known gap 1.6%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

#### Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.

### Case file: seasonal

**Opened:** month 10  
**Final decision (month 12):** INVESTIGATE: sustained input drift

#### Timeline
| Month | Decision |
|---|---|
| 10 | WATCH: one-off breach, do not retrain |
| 11 | INVESTIGATE: sustained input drift |
| 12 | INVESTIGATE: sustained input drift |

#### Affected features (month 11)
| Feature | PSI | Status |
|---|---|---|
| credit_utilization | 1.33 | Red |
| annual_income | 0.47 | Red |
| loan_amount | 0.37 | Red |
| existing_loans | 0.28 | Red |

#### Affected cohorts
No cohort had a repeated red gap.

#### Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | red old-vs-new test in months [10, 11] |  | **Supported** |
| Repayment behaviour or model accuracy changed | none | largest known gap 0.7%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | inputs returned after month 11 |  | **Supported** |

#### Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.

### Case file: behaviour_only

**Opened:** month 10  
**Final decision (month 12):** CANDIDATE READY: needs human approval

#### Timeline
| Month | Decision |
|---|---|
| 10 | WATCH: one-off breach, do not retrain |
| 11 | HOLD: candidate failed checks |
| 12 | CANDIDATE READY: needs human approval |

#### Affected features (month 9)
| Feature | PSI | Status |
|---|---|---|
| latency_ms | 0.00 | Green |
| annual_income | 0.00 | Green |
| credit_utilization | 0.00 | Green |
| existing_loans | 0.00 | Green |

No feature drifted, so applicants look unchanged.

#### Affected cohorts
channel: Branch, channel: Mobile, channel: Web, employment_type: Gig, employment_type: Informal, employment_type: Salaried, employment_type: Self-Employed, tier: A, tier: B, tier: C

#### Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | none | old-vs-new test stayed below red | Not supported |
| Repayment behaviour or model accuracy changed | predictions off in months [7, 8, 9] | largest known gap 10.0%; outcomes known to month 9 | **Supported** |
| Failure limited to one channel | channel: Branch, channel: Mobile, channel: Web | all channels affected | Not supported |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

#### Candidate model checks (month 12)
- PASS: better overall
- PASS: no cohort worse
- PASS: overall calibration within 5 points
- PASS: every cohort within 5 points

#### Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.

### Case file: mobile_failure

**Opened:** month 10  
**Final decision (month 12):** HOLD: candidate failed checks

#### Timeline
| Month | Decision |
|---|---|
| 10 | WATCH: one-off breach, do not retrain |
| 11 | HOLD: candidate failed checks |
| 12 | HOLD: candidate failed checks |

#### Affected features (month 9)
| Feature | PSI | Status |
|---|---|---|
| latency_ms | 0.00 | Green |
| annual_income | 0.00 | Green |
| credit_utilization | 0.00 | Green |
| existing_loans | 0.00 | Green |

No feature drifted, so applicants look unchanged.

#### Affected cohorts
channel: Mobile, employment_type: Informal, tier: B, tier: C

#### Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | none | old-vs-new test stayed below red | Not supported |
| Repayment behaviour or model accuracy changed | predictions off in months [9] | largest known gap 5.2%; outcomes known to month 9 | **Supported** |
| Failure limited to one channel | channel: Mobile | other channels stable | **Supported** |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

#### Candidate model checks (month 12)
- PASS: better overall
- PASS: no cohort worse
- PASS: overall calibration within 5 points
- FAIL: every cohort within 5 points

Still predicted badly: tier: C (+5.4%)

#### Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.

### Case file: data_bug

**Opened:** month 8  
**Final decision (month 12):** HOLD: data fault, do not retrain

#### Timeline
| Month | Decision |
|---|---|
| 8 | HOLD: data fault, do not retrain |
| 9 | HOLD: data fault, do not retrain |
| 10 | HOLD: data fault, do not retrain |
| 11 | HOLD: data fault, do not retrain |
| 12 | HOLD: data fault, do not retrain |

#### Affected features (month 12)
| Feature | PSI | Status |
|---|---|---|
| annual_income | 0.72 | Red |
| account_age_days | 0.00 | Green |
| age | 0.00 | Green |
| existing_loans | 0.00 | Green |

The data failed its contract, so these scores are not trustworthy.

#### Affected cohorts
No cohort had a repeated red gap.

#### Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | duplicate application_id; out of range: annual_income | earlier months pass | **Supported** |
| Applicant population changed | none | old-vs-new test stayed below red | Not supported |
| Repayment behaviour or model accuracy changed | none | largest known gap 0.7%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

#### Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.


## AI assistance
Claude (Anthropic) was used to generate much of the code and the draft of this report.
The author ran the pipeline and is responsible for the final content.
