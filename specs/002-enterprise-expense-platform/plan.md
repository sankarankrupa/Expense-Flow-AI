# Technical Implementation Plan — Enterprise Upgrade

**Version:** v1.0 proposed. **Status:** design baseline, not implementation evidence.

## Architecture
- Frontend: React + TypeScript + Vite; Tailwind CSS; shadcn/ui; Lucide; Recharts; React Hook Form + Zod; TanStack Query.
- Backend: Python 3; FastAPI; Pydantic; SQLAlchemy 2; Alembic.
- Database: PostgreSQL for development/production parity; SQLite may remain only for isolated fast unit tests if supported behavior is equivalent.
- Tests: pytest + pytest-cov + FastAPI TestClient; Vitest + React Testing Library.
- Runtime: Docker Compose; GitHub Actions CI.

## Backend boundaries
`routers -> dependencies/auth -> schemas -> services/domain -> repositories/SQLAlchemy -> PostgreSQL`
- Routers handle HTTP concerns only.
- Authentication dependency verifies credential and loads active user/roles.
- Services own policy and state transitions.
- Repositories isolate persistence queries.
- Alembic owns schema evolution; do not call create_all in production.
- Receipt storage is an interface; local filesystem adapter for development.
- OCR/AI is an adapter interface with explicit provider and demo implementations.

## Frontend boundaries
- Route guards improve UX but are not security controls; API authorization is authoritative.
- Feature areas: auth, employee claims, manager approvals, finance, analytics, notifications, admin.
- TanStack Query owns server state; React Hook Form/Zod owns form state and client validation.
- API client centralizes auth, error envelope and request handling.
- Shared design tokens define colour, spacing, typography, focus and theme.

## PostgreSQL model (target)
users, roles, user_roles, departments, expense_categories, expense_claims, expense_items, receipts, approval_history, payments, notifications, audit_logs, policy_rules.
Use UUID or generated stable primary keys, foreign keys, unique claim reference, indexes for owner/status/date/category/department, UTC timestamps, numeric or integer-minor-unit money, and explicit constraints. Final columns and cardinalities must be approved in data-model.md before migrations are generated.

## Security controls
- Use Argon2id or another approved adaptive password hash.
- Prefer short-lived access tokens plus revocable refresh/session strategy; keep secrets out of source.
- Enforce object-level and role-level access in backend services.
- CORS allowlist; secure cookie/token handling; rate limit login; generic auth failure messages.
- Validate upload size, signature and MIME; random storage keys; private storage.
- Audit privileged changes and lifecycle transitions; redact credentials and sensitive receipt content from logs.

## Migration strategy
1. Preserve v4 SQLite schema and tests as baseline.
2. Introduce PostgreSQL schema and Alembic initial migration from approved data model.
3. Add deterministic seed data for demo roles and users only in development/demo profile.
4. Provide optional one-time import script if existing local SQLite demo data must be retained; validate row counts and monetary totals.
5. Keep rollback/recovery instructions.

## Test strategy
- Unit tests for domain rules and state machine.
- API tests for auth, authorization, validation, pagination and error contracts.
- PostgreSQL integration tests for constraints, transactions and migrations.
- Frontend tests for forms, role views, loading/error/empty states and accessibility basics.
- End-to-end employee → manager → finance workflow.
- Coverage threshold >85% separately; publish actual coverage artifacts; exclude only generated files and justified non-executable configuration.

## Delivery gates
No phase is complete until: spec reviewed; tasks mapped; code generated/updated; migrations applied; tests run from clean environment; actual coverage recorded; changelog updated; commit created.
