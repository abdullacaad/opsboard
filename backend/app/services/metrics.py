"""CPU and memory come from this machine (psutil); traffic metrics are simulated.

A background task samples CPU and memory on a fixed interval, so readings do not
depend on who is polling. History is in memory and resets on restart.
In a container, psutil may report the host's figures rather than the container's.
"""
import asyncio
import logging
import math
from collections import deque
from datetime import datetime, timedelta, timezone

import psutil

from app.core.config import settings

logger = logging.getLogger(__name__)
MAX_WINDOW = 60  # minutes
MAX_POINTS = 120
# name: (unit, base, amplitude)
SIMULATED = {
    "request_rate": ("req/s", 120.0, 35.0),
    "error_rate": ("%", 1.2, 0.8),
    "latency": ("ms", 180.0, 45.0),
}
_samples: deque = deque(maxlen=int(MAX_WINDOW * 60 / settings.sample_interval) + 1)


def sample(cpu_interval: float | None = None) -> None:
    _samples.append({
        "timestamp": datetime.now(timezone.utc),
        "cpu": psutil.cpu_percent(interval=cpu_interval),
        "memory": psutil.virtual_memory().percent,
    })


def latest() -> dict[str, float]:
    now = datetime.now(timezone.utc).timestamp()
    values = {name: _wave(now, base, amp) for name, (_, base, amp) in SIMULATED.items()}
    return values | {k: _samples[-1][k] for k in ("cpu", "memory")}


async def run_sampler(on_sample=None) -> None:
    while True:
        await asyncio.sleep(settings.sample_interval)
        sample()
        if on_sample:
            try:
                on_sample(latest())
            except Exception:  # a failed check must not stop sampling
                logger.exception("Alert check failed")


def _downsample(rows: list, key: str) -> list:
    """Average neighbouring samples so a long window stays light to draw."""
    size = max(1, math.ceil(len(rows) / MAX_POINTS))
    buckets = [rows[i:i + size] for i in range(0, len(rows), size)]
    return [
        {"timestamp": b[-1]["timestamp"], "value": round(sum(r[key] for r in b) / len(b), 2)}
        for b in buckets
    ]


def _wave(ts: float, base: float, amplitude: float) -> float:
    """Repeatable for a given time, so history does not jump between polls."""
    noise = 0.7 * math.sin(ts / 47) + 0.3 * math.sin(ts / 7)
    return round(base + amplitude * noise, 2)


def snapshot(window: int = 5) -> dict:
    if not _samples:
        sample(cpu_interval=0.1)
    now = datetime.now(timezone.utc)
    start = now - timedelta(minutes=window)
    rows = [r for r in _samples if r["timestamp"] >= start] or [_samples[-1]]
    result = {
        name: {
            "source": "real", "unit": "%", "current": _samples[-1][name],
            "history": _downsample(rows, name),
        }
        for name in ("cpu", "memory")
    }
    step = max(5, math.ceil(window * 60 / MAX_POINTS))
    times = [now - timedelta(seconds=step * i) for i in reversed(range(window * 60 // step))]
    for name, (unit, base, amplitude) in SIMULATED.items():
        history = [
            {"timestamp": t, "value": _wave(t.timestamp(), base, amplitude)}
            for t in times
        ]
        result[name] = {
            "source": "simulated", "unit": unit,
            "current": history[-1]["value"], "history": history,
        }
    return result
