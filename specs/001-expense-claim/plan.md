# Implementation Plan

Spec version: v1. Scope: backend only in this iteration.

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
