# Case file: data_bug

**Opened:** month 8  
**Final decision (month 12):** HOLD: data fault, do not retrain

## Timeline
| Month | Decision |
|---|---|
| 8 | HOLD: data fault, do not retrain |
| 9 | HOLD: data fault, do not retrain |
| 10 | HOLD: data fault, do not retrain |
| 11 | HOLD: data fault, do not retrain |
| 12 | HOLD: data fault, do not retrain |

## Affected features (month 12)
| Feature | PSI | Status |
|---|---|---|
| annual_income | 0.72 | Red |
| account_age_days | 0.00 | Green |
| age | 0.00 | Green |
| existing_loans | 0.00 | Green |

The data failed its contract, so these scores are not trustworthy.

## Affected cohorts
No cohort had a repeated red gap.

## Competing hypotheses
| Hypothesis | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| Data or pipeline fault | duplicate application_id; out of range: annual_income | earlier months pass | **Supported** |
| Applicant population changed | none | old-vs-new test stayed below red | Not supported |
| Repayment behaviour or model accuracy changed | none | largest known gap 0.7%; outcomes known to month 9 | Not supported |
| Failure limited to one channel | none | no repeated channel gap | Not supported |
| Temporary or seasonal change | none | no return to normal seen | Not supported |

## Limits of this case file
Data is simulated. Outcomes arrive 3 months late, so months 10 to 12 cannot yet be judged on repayment.
