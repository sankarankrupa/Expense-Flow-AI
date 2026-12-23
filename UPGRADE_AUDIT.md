# Expense Claim SDD v4 — Audit and Upgrade Handoff

Audit basis: uploaded ZIP contents and prior reported backend test run. The ZIP README states that Spec-Kit CLI was not run and the code was generated in a single agent session across four iterations. The uploaded baseline uses React 18/Vite JavaScript, FastAPI, SQLAlchemy and SQLite.

## Baseline scope found in source specifications
- Employee submits claims; manager approves/rejects.
- Category per-claim and monthly spending limits.
- Duplicate and 30-day expense-window checks.
- Withdraw submitted claims.
- Basic spending summary and dashboard components.
- Existing backend uses an `X-Employee-Id` identity header; this is not secure authentication.

## Gaps against requested enterprise scope
Authentication/session security, Finance/Admin roles, draft editing, PostgreSQL/Alembic, receipts, OCR adapter, notifications, audit logs, finance payments, advanced analytics, dark mode, and complete deployment/documentation evidence need implementation and tests.

## Test evidence caveat
The previous audit in this conversation reported 78 backend tests passing and 97.85% backend line coverage. Frontend tests were not verified. These figures are historical reported evidence, not a fresh clean-environment rerun performed while preparing this upgrade package. Re-run both suites and archive raw reports before assessment.

## Critical next steps
1. Review proposed `specs/002-enterprise-expense-platform/` and settle auth transport, OCR provider/demo, storage and policy decisions.
2. Run the installed/current Spec-Kit workflow and record exact version and commands.
3. Implement in ordered iterations; preserve v4 as baseline.
4. Do not claim the target application is complete until every acceptance criterion has implementation and test evidence.
