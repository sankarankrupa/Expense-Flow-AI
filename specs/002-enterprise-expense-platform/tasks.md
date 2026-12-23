# Upgrade Tasks — Ordered, Testable Work Packages

This plan does not claim these tasks have been implemented.

## Gate 0 — baseline and Spec-Kit
- [ ] Preserve v4 baseline and record its test command/results in a reproducible environment.
- [ ] Review `.specify/memory/constitution.md`; amend security, four-role, PostgreSQL, accessibility and traceability rules.
- [ ] Run Spec-Kit initialization/doctor or supported equivalent; record exact CLI version and commands.
- [ ] Run spec review/analyze; resolve contradictions and approve open decisions.
- [ ] Create requirement-to-task-to-test traceability matrix.

## Iteration 1 — secure identity and claim drafts
- [ ] Generate auth/session, users/roles and department specifications.
- [ ] Generate PostgreSQL/Alembic schema and migration tests.
- [ ] Implement login/logout/me, password hashing, revocation/expiry and server-side role checks.
- [ ] Implement create/edit/delete draft, submit, claim reference and field validation.
- [ ] Add ownership, privilege-escalation and negative API tests.
- [ ] Regression-test v4 money, monthly limit, duplicate, date-window and validation-order rules.

## Iteration 2 — manager state machine and finance
- [ ] Specify and implement lifecycle transition service.
- [ ] Implement assigned-report approval queue and immutable approval history.
- [ ] Implement rejection comments, resubmission rules and self-approval prevention.
- [ ] Implement finance queue, payment record and PAID transition.
- [ ] Add transactional and concurrency tests.

## Iteration 3 — dashboards and analytics
- [ ] Define role-scoped analytics API schemas and aggregation semantics.
- [ ] Implement KPI, monthly, category, department and status endpoints.
- [ ] Implement responsive employee/manager/finance dashboards and filters.
- [ ] Test aggregate reconciliation against database fixtures.

## Iteration 4 — receipts and AI-assisted checks
- [ ] Specify upload limits, MIME/signature validation, private storage and authorization.
- [ ] Implement receipt upload, metadata, preview/download and cleanup policy.
- [ ] Implement duplicate/anomaly rule adapter with explainable flags.
- [ ] Implement OCR provider interface and clearly labelled demo adapter.
- [ ] Test malicious/oversized files, access control and AI fallback behavior.

## Iteration 5 — notifications, accessibility and polish
- [ ] Specify notification event matrix, deduplication and unread behavior.
- [ ] Implement in-app notification creation/list/read/unread count.
- [ ] Add accessible labels, focus management, keyboard flows and contrast checks.
- [ ] Add light/dark themes, skeletons, empty/error states and toast feedback.
- [ ] Run frontend component, integration and accessibility-oriented tests.

## Iteration 6 — final validation and release
- [ ] Run clean backend and frontend install/test/coverage commands.
- [ ] Run PostgreSQL migration and end-to-end employee-manager-finance tests.
- [ ] Verify both line coverage gates exceed 85%; archive raw reports.
- [ ] Build and start Docker Compose from clean checkout.
- [ ] Generate OpenAPI snapshot, screenshots and demo data.
- [ ] Complete README, architecture, setup, troubleshooting and assessor demo guide.
- [ ] Complete traceability matrix and SPEC_CHANGELOG with real results.
- [ ] Tag release and verify Git working tree and commit history.

## Definition of done per task
Specification approved; generated implementation traceable; tests added and executed; no fabricated results; changelog updated; reviewer can reproduce from documented commands.
