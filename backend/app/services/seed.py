from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tables import Alert, Deployment, LogEntry, Service

SERVICES = [
    ("api-gateway", "healthy", 99.98, 42),
    ("auth-service", "healthy", 99.95, 61),
    ("payments", "degraded", 98.70, 410),
    ("search", "healthy", 99.90, 88),
    ("worker", "down", 95.20, 0),
]


def seed(db: Session) -> None:
    """Add demo data once; an existing database is left alone."""
    if db.scalar(select(Service).limit(1)):
        return
    now = datetime.now(timezone.utc)

    def ago(minutes: int) -> datetime:
        return now - timedelta(minutes=minutes)

    db.add_all(
        Service(name=n, status=s, uptime_percent=u, latency_ms=l)
        for n, s, u, l in SERVICES
    )
    db.add_all(
        Alert(service=s, severity=sev, status=st, message=m, created_at=ago(t))
        for s, sev, st, m, t in [
            ("worker", "critical", "firing", "No heartbeat for 5 minutes", 6),
            ("payments", "warning", "firing", "Latency above 400 ms", 14),
            ("search", "info", "resolved", "Index rebuild finished", 180),
        ]
    )
    db.add_all(
        Deployment(service=s, version=v, status=st, duration_seconds=d,
                   deployed_at=ago(t))
        for s, v, st, d, t in [
            ("payments", "v2.4.1", "success", 94, 25),
            ("worker", "v1.9.0", "failed", 141, 40),
            ("auth-service", "v3.1.2", "success", 78, 300),
            ("search", "v1.4.0", "rolled_back", 203, 1500),
        ]
    )
    messages = [
        ("api-gateway", "INFO", "Request completed with status 200"),
        ("auth-service", "INFO", "Token issued"),
        ("payments", "WARN", "Upstream response slow"),
        ("search", "INFO", "Query served from cache"),
        ("worker", "ERROR", "Connection to queue refused"),
    ]
    db.add_all(
        LogEntry(service=s, level=level, message=m, created_at=ago(i))
        for i in range(50)
        for s, level, m in [messages[i % len(messages)]]
    )
    db.commit()
