# Implementation Plan

Spec version: v2. Scope: backend only in this iteration.

## v3 notes: frontend
```
frontend/
  package.json, vite.config.js (proxy /api, vitest config with 85% line threshold)
  index.html
  src/
    main.jsx, App.jsx, api.js, format.js, styles.css
    components/ SpendingCards.jsx, ClaimForm.jsx, MyClaims.jsx, TeamClaims.jsx, StatusBadge.jsx
    test/ setup.js, *.test.jsx
```
- `App` owns state and calls `api`. Components receive data and callbacks as props.
- Tests mock `src/api.js` for component tests and mock `fetch` for `api.js` tests.

## v2 notes
- `create_claim` applies the checks in the order given by BR-14.
- Monthly usage is a SUM query over SUBMITTED and APPROVED claims of one employee and category with `expense_date` in `[first of month, first of next month)`.
- Duplicate check is an EXISTS style query on employee, category, expense date and amount for SUBMITTED and APPROVED claims.
- New service `spending_summary` and `parse_month`. New schema `SpendingOut`.
- `DELETE /api/claims/{id}` calls `withdraw_claim` and sets status WITHDRAWN.

## Stack
Python 3.13, FastAPI, SQLAlchemy 2, Pydantic v2, SQLite, pytest, pytest-cov, httpx.

## Layout
```
backend/
  app/
    main.py        app factory, exception handlers, seed on startup
    database.py    engine, session, Base, get_db
    models.py      ORM models per data-model.md
    schemas.py     Pydantic request/response models (camelCase aliases)
    errors.py      DomainError subclasses mapped to the error envelope
    money.py       to_minor(Decimal) and to_major(int) helpers
    services.py    business rules BR-1..BR-8
    routers.py     HTTP endpoints per contracts/rest-api.md
    seed.py        seed data per spec
    clock.py       today() dependency, overridable in tests
  tests/
  requirements.txt
  pytest.ini
```

## Notes
- JSON uses camelCase via Pydantic aliases.
- Request `amount` is a `Decimal` with 2 decimal places. Services receive integer minor units.
- Responses convert minor units to a number in rupees.
- Acting employee comes from `X-Employee-Id` through a dependency.

## v4 notes: visual design
- New component `components/SummaryTiles.jsx` with props `spending` and `claims`.
- Styling stays in `styles.css`. Tables are wrapped in a `.table-wrap` element.
- `.github/workflows/tests.yml` runs both test suites on every push.
- `run.bat` and `run.sh` start both servers.
