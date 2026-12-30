import pytest

from app.core.database import SessionLocal
from app.services.seed import seed


def test_metrics_are_labelled(client):
    data = client.get("/api/metrics").json()
    assert {k: v["source"] for k, v in data.items()} == {
        "cpu": "real", "memory": "real", "request_rate": "simulated",
        "error_rate": "simulated", "latency": "simulated",
    }
    assert len(data["latency"]["history"]) == 60
    assert 0 <= data["memory"]["current"] <= 100


@pytest.mark.parametrize(
    "path,count", [("services", 5), ("alerts", 3), ("deployments", 4), ("logs", 50)]
)
def test_lists_return_seeded_data(client, path, count):
    response = client.get(f"/api/{path}")
    assert response.status_code == 200
    assert len(response.json()) == count
    assert all(row["source"] == "simulated" for row in response.json())


def test_filters_and_limits(client):
    firing = client.get("/api/alerts?status=firing").json()
    assert len(firing) == 2 and all(a["status"] == "firing" for a in firing)
    logs = client.get("/api/logs?level=ERROR&service=worker&limit=3").json()
    assert len(logs) == 3
    assert all(l["level"] == "ERROR" and l["service"] == "worker" for l in logs)
    assert len(client.get("/api/deployments?limit=2").json()) == 2


@pytest.mark.parametrize(
    "path", ["logs?limit=0", "logs?level=DEBUG", "alerts?status=x", "deployments?limit=101"]
)
def test_invalid_query_is_rejected(client, path):
    assert client.get(f"/api/{path}").status_code == 422


def test_timestamps_are_utc(client):
    assert client.get("/api/logs?limit=1").json()[0]["created_at"].endswith("Z")


def test_seed_runs_once(client):
    with SessionLocal() as db:
        seed(db)
    assert len(client.get("/api/services").json()) == 5
