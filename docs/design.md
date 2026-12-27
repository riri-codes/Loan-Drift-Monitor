# Part 1: Drift Detection Framework and Monitoring Architecture

## Scenario
A bank uses a model to predict whether a loan applicant will default. This project monitors
that model to find out when it stops being reliable. The data is synthetic.

## What could change
| Real-life change | Effect on data or behaviour | Type |
|---|---|---|
| Job losses | Lower incomes, more missed payments | Data and concept drift |
| Interest rate rise | Similar borrowers default more often | Concept drift |
| Inflation | Incomes and loan amounts shift | Data drift |

## Architecture
    Monthly loan data
        -> Data quality check
        -> Data drift check (have applicants changed?)
        -> Performance check (have predictions got worse?)
        -> Alert: Green / Amber / Red
        -> Root cause investigation
        -> Retrain -> Test -> Approve -> Use

## Monitoring plan
| Check | Method | How often |
|---|---|---|
| Number features | PSI and KS test | Monthly |
| Category features | PSI and chi-square test | Monthly |
| Model performance | AUC and default rate | When outcomes are known |
| Feature importance | SHAP comparison | Monthly |

## Starting alert levels (to be tested in Part 7)
- Green: PSI below 0.10
- Amber: PSI from 0.10 to 0.25, investigate
- Red: PSI above 0.25, or a clear drop in AUC

## Limitations
Loan outcomes arrive months later, so performance problems are seen with a delay.
A change in the data does not always mean the model has become worse.

AI assistance: this design was drafted with Claude and reviewed by the author.

## What I observed in Part 2
The changes started in month 7, but income reached amber only in month 9 because the drop
was gradual. Age and credit score stayed stable, and months 4-6 raised no alerts.

Data drift gives an early warning, while defaults confirm later whether the model is actually wrong.
Old vs new test: a score near 0.5 means the computer can't tell them apart. It reaches amber in month 8, one month earlier than PSI did. It looks at all features together, so it can pick up several small changes at once.
Importance: by month 12, income and loan amount have more influence and credit score less.
Checking features together detected the change earlier than checking them one at a time." That holds for this data; it isn't guaranteed everywhere.

What month 12 tells you

About 9 points of the extra defaults come from different applicants, and about 24 points from changed behaviour. So it's mostly concept drift.
Income and loan amount are the biggest data causes.
Applicants with a large loan compared with their income are far worse than predicted (about 67% actual, 30% expected).
Applicants changed, but the bigger problem was that people with large loans started defaulting much more than before

Retraining isn't automatically a fix. My system checks the new model before anyone approves it.