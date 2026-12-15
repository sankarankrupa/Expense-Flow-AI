# Data Model

Database: SQLite, file `expense.db` (tests use in-memory). Money columns hold integer minor units (paise).

## employees
| column | type | notes |
|---|---|---|
| id | integer PK | |
| name | text | not null |
| role | text | `EMPLOYEE` or `MANAGER` |
| manager_id | integer FK employees.id | nullable |

## categories
| column | type | notes |
|---|---|---|
| id | integer PK | |
| code | text unique | `TRAVEL`, `MEALS`, `ACCOMMODATION`, `SUPPLIES` |
| name | text | display name |
| per_claim_limit | integer | minor units |
| monthly_limit | integer | minor units |

## expense_claims
| column | type | notes |
|---|---|---|
| id | integer PK | |
| employee_id | integer FK | not null |
| category_id | integer FK | not null |
| amount | integer | minor units, > 0 |
| expense_date | date | not null |
| description | text | 1 to 200 chars |
| status | text | `SUBMITTED`, `APPROVED`, `REJECTED`, `WITHDRAWN` (WITHDRAWN added in v2) |
| manager_comment | text | nullable |
| created_at | datetime | UTC |
| decided_at | datetime | nullable |
