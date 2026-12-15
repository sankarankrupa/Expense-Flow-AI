from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app import clock
from app.database import Base, get_db, make_engine
from app.main import create_app
from app.seed import seed

ALICE = {"X-Employee-Id": "2"}
BOB = {"X-Employee-Id": "3"}
CAROL = {"X-Employee-Id": "1"}

TODAY = date(2026, 12, 15)  # fixed clock for every test (Tuesday)

TRAVEL, MEALS, ACCOMMODATION, SUPPLIES = 1, 2, 3, 4  # category ids from seed order


@pytest.fixture()
def session_factory():
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with factory() as db:
        seed(db)
    yield factory
    engine.dispose()


@pytest.fixture()
def db(session_factory):
    with session_factory() as session:
        yield session


@pytest.fixture()
def client(session_factory):
    app = create_app()

    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[clock.today] = lambda: TODAY
    return TestClient(app)


def claim_body(**overrides):
    body = {
        "categoryId": MEALS,
        "amount": 1250.50,
        "expenseDate": "2026-12-10",
        "description": "Client lunch",
    }
    body.update(overrides)
    return body
