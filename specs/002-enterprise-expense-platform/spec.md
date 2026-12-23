# Enterprise Employee Expense Claim Platform — Functional Specification

**Specification version:** v1.0 (upgrade baseline)  
**Supersedes:** none; extends `001-expense-claim` without deleting its history.  
**Status:** Proposed; implementation must not be described as complete until generated, tested and verified.

## 1. Objective
Evolve the existing employee expense-claim demonstration into an enterprise-style system for the SME 2026 AI in Action Greenfield Development assessment. Preserve existing validated claim rules where compatible, while introducing secure identity, four roles, drafts, receipts, finance reimbursement, notifications, analytics and deployment.

## 2. Actors and authorization
- **EMPLOYEE:** create, view and edit own DRAFT claims; submit; view own status/history; withdraw only where policy permits.
- **MANAGER:** view claims of assigned direct reports; approve or reject submitted claims with a recorded decision and comment rules.
- **FINANCE:** view approved claims, record payment references/dates, mark claims paid, export finance reports.
- **ADMIN:** manage users, roles, departments, categories, policy limits and system configuration; access audit events.
- A user may have one or more explicitly assigned roles, but authorization is evaluated server-side for every protected operation.
- A claimant must never approve their own claim. Managers may act only on claims within their configured approval scope. Finance cannot alter the manager's decision.

## 3. Claim lifecycle
`DRAFT -> SUBMITTED -> UNDER_REVIEW -> APPROVED | REJECTED`
`APPROVED -> PAYMENT_PENDING -> PAID`
`DRAFT -> DELETED` (soft-delete or audited deletion policy)
`SUBMITTED -> WITHDRAWN` only if policy permits and no review decision exists.
A rejected claim may be revised by its owner and resubmitted through a documented transition; preserve prior decisions in approval history. Invalid transitions return HTTP 409 `INVALID_STATE`.

## 4. Functional requirements
### Authentication and identity
- FR-AUTH-01 Login with secure password verification; never store plaintext passwords.
- FR-AUTH-02 Logout/revocation and expiry for authenticated sessions/tokens.
- FR-AUTH-03 `/api/auth/me` returns current identity and roles.
- FR-AUTH-04 All protected APIs derive identity from verified credentials, never a caller-controlled employee ID header.
- FR-AUTH-05 Admin can provision/deactivate accounts; inactive accounts cannot authenticate.

### Claims
- FR-CLAIM-01 Employee creates a DRAFT with title, category, expense date, amount, currency, business purpose, description, project/cost centre and payment method.
- FR-CLAIM-02 Employee edits/deletes own DRAFT only.
- FR-CLAIM-03 Employee submits a valid DRAFT; submission assigns a unique human-readable claim reference.
- FR-CLAIM-04 Validate required fields, amount precision, supported currency, date window, category policy and attachment requirements.
- FR-CLAIM-05 List/detail endpoints enforce ownership and role scope, pagination, sorting and filters.
- FR-CLAIM-06 Store amounts as integer minor units or fixed precision Decimal; never use binary floating point for monetary calculations.
- FR-CLAIM-07 Currency defaults to INR and all UI monetary values use locale-aware formatting.

### Approval
- FR-APP-01 Managers view pending claims from assigned reports.
- FR-APP-02 Manager may approve or reject with optional/required comment according to policy; rejection comment is mandatory.
- FR-APP-03 Persist immutable approval history including actor, action, timestamp and comment.
- FR-APP-04 Enforce lifecycle transitions atomically in the service layer and database transaction.

### Receipts
- FR-REC-01 Upload PDF, JPEG and PNG subject to configurable size and content limits.
- FR-REC-02 Validate extension, MIME type and file signature; generate opaque storage names; prevent path traversal.
- FR-REC-03 Store metadata and claim association; authorize downloads.
- FR-REC-04 Preview supported files safely in the UI.
- FR-REC-05 AI/OCR extraction is optional and must be explicitly labelled as real provider-backed extraction or demo/sample mode. Never present sample data as real extraction.

### Finance
- FR-FIN-01 Finance lists APPROVED/PAYMENT_PENDING claims with filters.
- FR-FIN-02 Finance records payment amount, payment date, transaction/reference ID and actor.
- FR-FIN-03 Mark claim PAID only after required payment fields validate.
- FR-FIN-04 Finance reports reconcile to persisted claim/payment records.

### Analytics and dashboard
- FR-AN-01 Role-scoped KPIs: claim count, submitted/pending, approved, rejected, paid and total amounts.
- FR-AN-02 Monthly trend, category distribution, department spending and approval status charts.
- FR-AN-03 Date, category, department and status filters apply consistently to API and chart totals.
- FR-AN-04 Dashboard totals must be computed from database queries, not hard-coded demo constants.

### Notifications
- FR-NOT-01 Create in-app notification on submit, approve, reject, resubmit and paid transitions.
- FR-NOT-02 List, paginate and mark notifications read; expose unread count.
- FR-NOT-03 Notification creation must be transactionally consistent or reliably retried; no duplicate notification on retry.

### AI-assisted checks
- FR-AI-01 Detect likely duplicates using configurable matching signals and return explainable flags.
- FR-AI-02 Suggest category/merchant/amount/date from receipt only when a real OCR provider is configured; otherwise demo mode is visibly labelled.
- FR-AI-03 Policy/anomaly checks flag for human review and never automatically reject claims.
- FR-AI-04 Record provider, model/rule version, confidence and user override where applicable.

### Accessibility and UX
- FR-UX-01 Responsive employee, manager, finance and admin experiences for desktop/tablet/mobile.
- FR-UX-02 Keyboard-operable navigation/forms/dialogs, visible focus, semantic labels and accessible validation.
- FR-UX-03 Loading, empty, error and success states; toast messages must not be the only way to communicate important errors.
- FR-UX-04 Light/dark themes with adequate contrast; do not use colour alone to communicate status.

### Audit and operations
- FR-AUD-01 Record security-relevant and business-critical events without logging secrets.
- FR-OPS-01 Provide health/readiness endpoints and structured logs.
- FR-OPS-02 Support Docker Compose startup for frontend, API and PostgreSQL.
- FR-OPS-03 Provide reproducible migrations, seed/demo data and documented backup/configuration practices.

## 5. Retained baseline business rules
The v4 demonstration's existing amount precision, positive amount, future-date rejection, description length, per-claim limit, monthly limit, duplicate detection, 30-day receipt window and validation ordering are retained unless a policy decision explicitly supersedes them. Existing validation order and exact error codes must be captured in regression tests before refactoring.

## 6. Non-functional requirements
- Security: password hashing using a current adaptive password hash; secret configuration via environment; least privilege; server-side authorization; safe uploads; no secrets in source control.
- Reliability: transaction boundaries around state changes, approvals, payment and notifications.
- Performance: paginated list APIs; indexes for common filters; avoid unbounded result sets.
- Maintainability: layered API/router, schema, service, persistence and integration boundaries.
- Accessibility: target WCAG 2.2 AA for key user journeys.
- Compatibility: pin supported dependency versions and document runtime versions.
- Testing: backend and frontend line coverage each greater than 85%, measured by actual CI reports; critical workflows covered by integration tests.

## 7. Acceptance criteria
- AC-01 Unauthenticated requests to protected endpoints return 401.
- AC-02 Employee cannot read or mutate another employee's claim.
- AC-03 Employee can create, edit and delete only own DRAFT claims.
- AC-04 Submitting a valid draft produces a unique claim reference and SUBMITTED state.
- AC-05 Invalid claims return structured, field-specific validation errors.
- AC-06 Manager can act only on assigned reports' submitted claims.
- AC-07 Employee cannot approve own claim, including when also assigned a manager role.
- AC-08 Approval/rejection records immutable history and enforces state transitions.
- AC-09 Receipt uploads reject unsupported, oversized and content-mismatched files.
- AC-10 Authorized users can preview/download claim receipts; unauthorized users cannot.
- AC-11 Finance can mark an approved claim paid only with valid payment details.
- AC-12 Dashboard aggregates equal independently queried database totals for the same filters.
- AC-13 Notifications are generated for each required lifecycle event and unread counts reconcile.
- AC-14 Duplicate/anomaly checks flag candidates for human review and expose their rationale.
- AC-15 Demo OCR is clearly labelled and never represented as provider-backed AI.
- AC-16 Core workflows work at mobile and desktop breakpoints and are keyboard accessible.
- AC-17 Backend and frontend each exceed 85% line coverage in a clean CI run.
- AC-18 Docker Compose starts all required services and migrations complete successfully.
- AC-19 Every delivered behavior maps to a specification requirement and automated test.
- AC-20 No implementation change is accepted without a corresponding specification/task revision and changelog entry.

## 8. Explicit exclusions / decisions required
- Email/SMS delivery is optional; in-app notifications are required.
- OCR provider and credentials are not selected; use a labelled demo adapter until selected.
- Cloud object storage is not selected; local development storage must be isolated behind a storage interface.
- Multi-currency conversion is not in scope unless an exchange-rate source and accounting policy are approved.
- SSO, payroll integration and bank payment initiation are out of scope unless separately specified.
