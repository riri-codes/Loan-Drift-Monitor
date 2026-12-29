# Case file: sudden

**Opened:** month 7  
**Final decision (month 12):** INVESTIGATE: sustained input drift

## Timeline
| Month | Decision |
|---|---|
| 7 | WATCH: one-off breach, do not retrain |
| 8 | INVESTIGATE: sustained input drift |
| 9 | INVESTIGATE: sustained input drift |
| 10 | INVESTIGATE: sustained input drift |
| 11 | INVESTIGATE: sustained input drift |
| 12 | INVESTIGATE: sustained input drift |

## Affected features (month 12)
| Feature | PSI | Status |
|---|---|---|
| credit_utilization | 1.37 | Red |
| annual_income | 0.47 | Red |
| loan_amount | 0.36 | Red |
| existing_loans | 0.27 | Red |

## Affected cohorts
No cohort had a repeated red gap.

## Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | red old-vs-new test in months [7, 8, 9, 10, 11, 12] |  | **Supported** |
| Repayment behaviour or model accuracy changed | none | largest known gap 4.6%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

## Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.
