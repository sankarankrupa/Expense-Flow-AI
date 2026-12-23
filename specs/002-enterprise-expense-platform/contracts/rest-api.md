# REST API Contract — Target v1

Base path: `/api`. JSON uses camelCase. All protected endpoints require verified authentication. Standard errors: `{ "error": { "code": "...", "message": "...", "fields": {} } }`.

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | /auth/login | Public | Authenticate |
| POST | /auth/logout | Authenticated | Revoke session |
| GET | /auth/me | Authenticated | Current identity and roles |
| GET/POST | /claims | Employee+ | List scoped claims / create draft |
| GET/PATCH/DELETE | /claims/{id} | Owner or authorized role | Read/update/delete draft |
| POST | /claims/{id}/submit | Owner | Validate and submit |
| GET | /approvals/pending | Manager | Assigned pending queue |
| POST | /claims/{id}/approve | Assigned manager | Approve |
| POST | /claims/{id}/reject | Assigned manager | Reject with comment |
| GET | /claims/{id}/history | Authorized scope | Approval history |
| POST | /claims/{id}/receipts | Owner while editable | Upload receipt |
| GET | /receipts/{id} | Authorized scope | Secure receipt download |
| GET | /finance/claims | Finance | Approved/reimbursement queue |
| POST | /claims/{id}/mark-paid | Finance | Record payment |
| GET | /analytics/summary | Role-scoped | KPI aggregates |
| GET | /analytics/monthly | Role-scoped | Monthly series |
| GET | /analytics/categories | Role-scoped | Category breakdown |
| GET | /notifications | Authenticated | List own notifications |
| PATCH | /notifications/{id}/read | Owner | Mark read |
| GET | /notifications/unread-count | Authenticated | Unread count |
| GET | /admin/users | Admin | User administration |
| POST/PATCH | /admin/users | Admin | Provision/update account |
| GET | /admin/audit-logs | Admin | Audit search |
| GET | /health | Public/internal | Liveness |
| GET | /ready | Internal | Database readiness |

## Contract rules
- Lists accept `page`, `pageSize` (bounded), `sort`, `status`, `from`, `to`, `categoryId`, and role-appropriate filters.
- Return 200 for reads/updates, 201 for creates/uploads, 204 for successful deletion where no body is returned.
- 400 malformed request; 401 missing/invalid credentials; 403 insufficient permission; 404 absent/out-of-scope resource (avoid leaking existence); 409 invalid transition/duplicate; 413 upload too large; 415 unsupported media; 422 domain validation; 500 generic unexpected error.
- Never accept `employeeId` from client as the identity for a protected operation.
- Exact request/response JSON schemas, pagination envelope, token/session transport, and refresh strategy must be finalized before implementation.
