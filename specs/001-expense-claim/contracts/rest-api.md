# REST Contract

Base path `/api`. JSON in and out. Dates are ISO `YYYY-MM-DD`. Datetimes are ISO 8601 UTC. Money fields are JSON numbers in rupees with at most 2 decimals.
Write calls (POST, PATCH, DELETE) require header `X-Employee-Id: <int>`.

## Error envelope
```json
{"error": {"code": "OVER_CLAIM_LIMIT", "message": "Amount 2000.01 exceeds the Meals per-claim limit of 2000.00."}}
```

| HTTP | code |
|---|---|
| 401 | UNAUTHENTICATED |
| 403 | FORBIDDEN |
| 404 | NOT_FOUND |
| 409 | INVALID_STATE |
| 422 | VALIDATION_ERROR, FUTURE_DATE, OVER_CLAIM_LIMIT, COMMENT_REQUIRED |

## Endpoints

### GET /api/employees
200 `[{id, name, role, managerId}]`

### GET /api/categories
200 `[{id, code, name, perClaimLimit, monthlyLimit}]`

### POST /api/claims
Header required. Body `{categoryId, amount, expenseDate, description}`.
201 `Claim`. Errors: 401, 404 (category), 422.

### GET /api/claims
Query: `employeeId`, `managerId`, `status`, `categoryId` (all optional). 200 `[Claim]` newest first.

### GET /api/claims/{id}
200 `Claim`. 404.

### PATCH /api/claims/{id}/approve
Header required. Body optional `{comment}`. 200 `Claim`. Errors: 401, 403, 404, 409.

### PATCH /api/claims/{id}/reject
Header required. Body `{comment}` (required, non-blank). 200 `Claim`. Errors: 401, 403, 404, 409, 422 (COMMENT_REQUIRED).

## Claim
```json
{
  "id": 1, "employeeId": 2, "employeeName": "Alice Employee",
  "categoryId": 2, "categoryCode": "MEALS", "categoryName": "Meals",
  "amount": 1250.50, "expenseDate": "2026-12-10",
  "description": "Client lunch", "status": "SUBMITTED",
  "managerComment": null, "createdAt": "...", "decidedAt": null
}
```
