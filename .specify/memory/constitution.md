# Expense Claim Constitution

Version: 1.1 (v3: frontend coverage gate set in vitest config)

## Principles

1. **Spec is the source of truth.** All behaviour is defined in `specs/`. Code under `backend/` and `frontend/` is a build artifact and is never edited by hand. To change behaviour, edit the spec and regenerate.
2. **Stack is fixed.** Backend: Python 3.13, FastAPI, SQLAlchemy 2.x, Pydantic v2, SQLite. Frontend: React 18, Vite, Vitest, React Testing Library. No other frameworks.
3. **Layering.** Routers handle HTTP only. Services hold business rules. Models hold persistence. Services never import from routers.
4. **Money is exact.** Amounts are stored as integer minor units (paise). Requests carry decimals with at most 2 places. No binary floating point arithmetic on money inside services.
5. **Uniform errors.** Every error response uses the envelope `{"error": {"code": "<UPPER_SNAKE>", "message": "<human text>"}}`.
6. **Validation at the edge.** Request bodies are validated by Pydantic. Business-rule violations are typed domain errors raised in the service layer.
7. **Tests are generated too.** Every service function and endpoint has tests for the success path, each validation failure, and each not-found or forbidden path.
8. **Quality gate.** Backend line coverage must be at least 85 percent (`pytest --cov=app --cov-fail-under=85`).
9. **Determinism.** Rules that depend on the current date take it from an injectable clock.
10. **Auth is out of scope.** The acting employee is identified by the `X-Employee-Id` header. No SSO, passwords or tokens.
