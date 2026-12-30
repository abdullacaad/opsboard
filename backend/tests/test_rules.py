import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.tables import Alert, LogEntry
from app.services import rules

CALM = {"cpu": 10, "memory": 10, "error_rate": 0.5, "latency": 100}


@pytest.fixture
def db():
    rules._streaks.clear()
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    rules._streaks.clear()


def run(db, times, **values):
    for _ in range(times):
        rules.evaluate(db, CALM | values)
    return db.scalars(select(Alert)).all()


def test_fires_once_after_three_breaches_then_resolves(db):
    assert run(db, 2, cpu=99) == []
    [alert] = run(db, 5, cpu=99)
    assert (alert.status, alert.source) == ("firing", "real")
    assert run(db, 2)[0].status == "firing"
    assert run(db, 1)[0].status == "resolved"
    assert len(db.scalars(select(LogEntry)).all()) == 2


def test_brief_spike_is_ignored(db):
    run(db, 2, latency=500)
    run(db, 1)
    assert run(db, 2, latency=500) == []


def test_rules_endpoint_labels_source(client):
    data = client.get("/api/alert-rules").json()
    assert [r["source"] for r in data] == ["real", "real", "simulated", "simulated"]


def test_log_search(client):
    found = client.get("/api/logs?q=TOKEN").json()
    assert len(found) == 10 and all("Token" in r["message"] for r in found)
    assert client.get("/api/logs", params={"q": "_"}).json() == []
