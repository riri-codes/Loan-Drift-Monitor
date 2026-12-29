# Case file: mobile_failure

**Opened:** month 10  
**Final decision (month 12):** HOLD: candidate failed checks

## Timeline
| Month | Decision |
|---|---|
| 10 | WATCH: one-off breach, do not retrain |
| 11 | HOLD: candidate failed checks |
| 12 | HOLD: candidate failed checks |

## Affected features (month 9)
| Feature | PSI | Status |
|---|---|---|
| latency_ms | 0.00 | Green |
| annual_income | 0.00 | Green |
| credit_utilization | 0.00 | Green |
| existing_loans | 0.00 | Green |

No feature drifted, so applicants look unchanged.

## Affected cohorts
channel: Mobile, employment_type: Informal, tier: B, tier: C

## Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | none | old-vs-new test stayed below red | Not supported |
| Repayment behaviour or model accuracy changed | predictions off in months [9] | largest known gap 5.2%; outcomes known to month 9 | **Supported** |
| Failure limited to one channel | channel: Mobile | other channels stable | **Supported** |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

## Candidate model checks (month 12)
- PASS: better overall
- PASS: no cohort worse
- PASS: overall calibration within 5 points
- FAIL: every cohort within 5 points

Still predicted badly: tier: C (+5.4%)

## Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.
