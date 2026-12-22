# Tasks

## v3 delta
- Scaffold frontend per plan.md.
- Implement api.js, format.js, components and App per ui-spec.md.
- Generate Vitest tests for UI-1 to UI-5 and for api.js and format.js.
- Enforce 85 percent line coverage in the vitest config.

## v2 delta
- Add errors DUPLICATE_CLAIM, EXPENSE_TOO_OLD, MONTHLY_LIMIT_EXCEEDED.
- Add WITHDRAWN status, `withdraw_claim`, `DELETE /api/claims/{id}`.
- Add monthly usage, duplicate and receipt-window checks in the order of BR-14.
- Add spending summary service and endpoint.
- Extend tests for AC-14 to AC-26.

## v1 tasks

1. Scaffold backend with requirements and pytest config (coverage gate 85).
2. Models, database, seed (employees, categories).
3. Errors, money helpers, exception handlers.
4. Schemas.
5. Services: create, list, get, approve, reject.
6. Routers.
7. Tests: money, services, API, error paths, seed.

## v4 delta
- Generate SummaryTiles (UI-7) with tests.
- Apply UI-6, UI-8 and UI-9 to the header, spending cards, tables and styles.
- Add the test workflow and run scripts.
