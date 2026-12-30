"""Threshold alert rules, checked after every background sample.

CPU and memory rules use real readings from this machine ("host").
Error rate and latency rules use simulated traffic ("traffic").
"""
from collections import defaultdict
from datetime import datetime, timezone
from typing import NamedTuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tables import Alert, LogEntry

SAMPLES_NEEDED = 3  # consecutive samples before firing or resolving


class Rule(NamedTuple):
    metric: str
    service: str
    severity: str
    threshold: float
    message: str


RULES = [
    Rule("cpu", "host", "critical", 90, "CPU above 90%"),
    Rule("memory", "host", "warning", 90, "Memory above 90%"),
    Rule("error_rate", "traffic", "critical", 1.8, "Error rate above 1.8%"),
    Rule("latency", "traffic", "warning", 220, "Latency above 220 ms"),
]
_streaks: dict = defaultdict(int)  # positive: breaching, negative: within limit


def evaluate(db: Session, values: dict[str, float]) -> None:
    now = datetime.now(timezone.utc)
    for rule in RULES:
        breach = values[rule.metric] > rule.threshold
        streak = _streaks[rule.metric]
        streak = max(streak, 0) + 1 if breach else min(streak, 0) - 1
        _streaks[rule.metric] = streak
        if abs(streak) < SAMPLES_NEEDED:
            continue
        firing = db.scalar(select(Alert).where(
            Alert.service == rule.service, Alert.message == rule.message,
            Alert.status == "firing"))
        if breach and not firing:
            db.add(Alert(service=rule.service, severity=rule.severity,
                         status="firing", message=rule.message, created_at=now))
            db.add(LogEntry(service=rule.service, level="WARN",
                            message=f"Alert firing: {rule.message}", created_at=now))
        elif not breach and firing:
            firing.status = "resolved"
            db.add(LogEntry(service=rule.service, level="INFO",
                            message=f"Alert resolved: {rule.message}", created_at=now))
    db.commit()
