# Requirement Traceability Matrix — Upgrade Baseline

| Requirement group | Spec reference | Planned implementation area | Required evidence |
|---|---|---|---|
| Authentication and roles | FR-AUTH-01..05, AC-01..02, AC-07 | backend auth/dependencies; frontend auth/routes | auth and privilege tests |
| Draft and claim lifecycle | FR-CLAIM-01..06, AC-03..05 | claim schemas/services/routers/forms | draft, submit, validation tests |
| Manager approvals | FR-APP-01..04, AC-06..08 | approval service/history/queue | role and state-machine integration tests |
| Receipts | FR-REC-01..05, AC-09..10 | storage adapter, receipt API/UI | upload security and access tests |
| Finance | FR-FIN-01..04, AC-11 | finance API/dashboard/payment model | payment lifecycle tests |
| Analytics | FR-AN-01..04, AC-12 | aggregate queries/charts | aggregate reconciliation tests |
| Notifications | FR-NOT-01..03, AC-13 | event service/notification API/UI | event and dedupe tests |
| AI checks | FR-AI-01..04, AC-14..15 | rules/OCR adapters | explainability and demo-mode tests |
| Accessibility | FR-UX-01..04, AC-16 | shared UI components | keyboard, semantics, contrast checks |
| Audit and deployment | FR-AUD-01, FR-OPS-01..03, AC-18..20 | audit service, Docker, CI, docs | clean deployment and traceability review |
| Coverage | NFR testing, AC-17 | pytest-cov, Vitest coverage | actual machine-readable coverage artifacts |

Implementation paths and test names must be filled with exact repository paths as each task is generated and completed.
