import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from app.services import metrics


@pytest.fixture(autouse=True)
def clean_samples():
    metrics._samples.clear()
    yield
    metrics._samples.clear()


def fill(count):
    now = datetime.now(timezone.utc)
    metrics._samples.extend(
        {"timestamp": now - timedelta(seconds=5 * i), "cpu": 40.0, "memory": 60.0}
        for i in reversed(range(count))
    )


def test_reading_does_not_add_samples(client):
    fill(3)
    client.get("/api/metrics")
    client.get("/api/metrics")
    assert len(metrics._samples) == 3


def test_window_filters_and_downsamples():
    fill(720)
    assert len(metrics.snapshot(5)["cpu"]["history"]) <= 61
    hour = metrics.snapshot(60)
    assert 100 <= len(hour["cpu"]["history"]) <= metrics.MAX_POINTS
    assert len(hour["latency"]["history"]) == 120
    assert hour["cpu"]["history"][0]["value"] == 40.0


@pytest.mark.parametrize("window", [0, 61])
def test_window_is_validated(client, window):
    assert client.get(f"/api/metrics?window={window}").status_code == 422


def test_sampler_collects(monkeypatch):
    monkeypatch.setattr(metrics, "settings", SimpleNamespace(sample_interval=0.01))

    async def run():
        task = asyncio.create_task(metrics.run_sampler())
        await asyncio.sleep(0.1)
        task.cancel()

    asyncio.run(run())
    assert len(metrics._samples) >= 2
