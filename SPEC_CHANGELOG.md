# SPEC Change Log

Each iteration is two git commits: a spec commit (tag `spec-vN`) and a generation commit (tag `gen-vN`).
Only files under `.specify/` and `specs/` are authored as specification. Everything under `backend/` and `frontend/` is generated.
Run `git log --oneline --decorate` to see the trail. `git diff spec-v1 spec-v2 -- specs .specify` shows exactly what changed in the spec.

| Iteration | Spec change (what was edited) | What regeneration produced | Result |
|---|---|---|---|
| **v1** `spec-v1` → `gen-v1` | Initial constitution, spec (FR-1 to FR-5, BR-1 to BR-8, AC-1 to AC-13), data model, REST contract, plan, tasks. Per-claim limit enforced, monthly limit stored but not enforced. | FastAPI backend: 3 tables, seed data (3 employees, 4 categories), money helpers (integer paise), service layer, 7 endpoints, error envelope, 44 pytest tests. | 44 passed, **97.35%** line coverage |
| **v2** `spec-v2` → `gen-v2` | Added BR-9 monthly limit, BR-10 30-day receipt window, BR-11 duplicate detection, BR-12 withdraw, BR-13 and BR-14 (what counts, validation order). Added FR-6 spending summary, FR-7 withdraw, status WITHDRAWN, AC-14 to AC-26. | Three new domain errors (MONTHLY_LIMIT_EXCEEDED, EXPENSE_TOO_OLD, DUPLICATE_CLAIM), monthly SUM query, duplicate check, spending summary service, `GET /api/employees/{id}/spending`, `DELETE /api/claims/{id}` (9 endpoints). | 78 passed, **97.85%** line coverage |
| **v3** `spec-v3` → `gen-v3` | Added `ui-spec.md` (UI-1 to UI-5), frontend section in the plan, frontend tasks, frontend coverage gate. Backend spec unchanged. | React 18 + Vite app: API client, formatting helpers, 5 components, App with spending progress bars, claim form, my claims, manager approval table. Vitest + React Testing Library tests. | 40 passed, **100%** line coverage. `vite build` succeeds. |

## Notes on what happened
- All three iterations passed the 85% coverage gate on the first run, so no iteration was needed to fix coverage. If your run lands below 85%, add a spec line to the constitution such as "every service function has tests for success, validation failure and not-found paths", regenerate, and record it as a new row.
- The v2 regeneration was applied as targeted edits to the existing generated files, driven by the spec diff, not by rebuilding the whole backend from scratch.
- Live smoke test against the running API: submit, duplicate rejection (409), over-limit rejection (422), reject without comment (422), approval, and spending summary showing used 1250.50 and remaining 8749.50.
