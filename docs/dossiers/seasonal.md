# Case file: seasonal

**Opened:** month 10  
**Final decision (month 12):** INVESTIGATE: sustained input drift

## Timeline
| Month | Decision |
|---|---|
| 10 | WATCH: one-off breach, do not retrain |
| 11 | INVESTIGATE: sustained input drift |
| 12 | INVESTIGATE: sustained input drift |

## Affected features (month 11)
| Feature | PSI | Status |
|---|---|---|
| credit_utilization | 1.33 | Red |
| annual_income | 0.47 | Red |
| loan_amount | 0.37 | Red |
| existing_loans | 0.28 | Red |

## Affected cohorts
No cohort had a repeated red gap.

## Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | none | all contract checks pass | Not supported |
| Applicant population changed | red old-vs-new test in months [10, 11] |  | **Supported** |
| Repayment behaviour or model accuracy changed | none | largest known gap 0.7%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | inputs returned after month 11 |  | **Supported** |

## Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.
