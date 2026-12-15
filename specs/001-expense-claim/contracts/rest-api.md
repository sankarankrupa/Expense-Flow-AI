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
| 409 | INVALID_STATE, DUPLICATE_CLAIM (v2) |
| 422 | VALIDATION_ERROR, FUTURE_DATE, OVER_CLAIM_LIMIT, COMMENT_REQUIRED, EXPENSE_TOO_OLD (v2), MONTHLY_LIMIT_EXCEEDED (v2) |

## Endpoints

### GET /api/employees
200 `[{id, name, role, managerId}]`

### GET /api/categories
200 `[{id, code, name, perClaimLimit, monthlyLimit}]`

### POST /api/claims
Header required. Body `{categoryId, amount, expenseDate, description}`.
201 `Claim`. Errors: 401, 404 (category), 409 (DUPLICATE_CLAIM), 422 (VALIDATION_ERROR, FUTURE_DATE, EXPENSE_TOO_OLD, OVER_CLAIM_LIMIT, MONTHLY_LIMIT_EXCEEDED).

### GET /api/claims
Query: `employeeId`, `managerId`, `status`, `categoryId` (all optional). 200 `[Claim]` newest first.

### GET /api/claims/{id}
200 `Claim`. 404.

### PATCH /api/claims/{id}/approve
Header required. Body optional `{comment}`. 200 `Claim`. Errors: 401, 403, 404, 409.

### PATCH /api/claims/{id}/reject
Header required. Body `{comment}` (required, non-blank). 200 `Claim`. Errors: 401, 403, 404, 409, 422 (COMMENT_REQUIRED).

### GET /api/employees/{id}/spending  (v2)
Query: `month` as `YYYY-MM` (optional, default is the month of today). 200
`[{categoryId, code, name, used, monthlyLimit, remaining, perClaimLimit}]` one row per category in category order.
`used` counts SUBMITTED and APPROVED claims by expense date month. `remaining` = `monthlyLimit` minus `used`, never below 0. Errors: 404 (employee), 422 (bad month).

### DELETE /api/claims/{id}  (v2)
Header required. Withdraws the caller's own SUBMITTED claim. 204 no body. Errors: 401, 403 (not claimant), 404, 409 (not SUBMITTED).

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
