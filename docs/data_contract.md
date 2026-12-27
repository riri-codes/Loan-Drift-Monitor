# Data contract

| Column | Type | Allowed values | Nulls allowed |
|---|---|---|---|
| application_id | text | unique | none |
| application_date | date | within the month being checked | none |
| age | whole number | 18 to 100 | none |
| annual_income | number, rupees per year | 10,000 to 10,00,00,000 | up to 1% |
| credit_utilization | number (1 = 100%) | 0 to 1.5 | up to 1% |
| account_age_days | whole number | 0 to (age - 18) x 365 | up to 1% |
| credit_score | whole number | 300 to 900 | up to 1% |
| channel | text | Mobile, Web, Branch | none |
| region | text | North, South, East, West | none |
| device | text | Android, iOS, Desktop, Branch terminal | none |
| tier | text | A, B, C | none |
| income_verified | yes/no | 0 or 1 | none |
| latency_ms | number | 0 or more | up to 1% |

These limits are our own assumptions. A value outside them is treated as a data fault to investigate.