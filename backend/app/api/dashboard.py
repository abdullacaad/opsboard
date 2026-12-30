from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import schemas, tables
from app.services import metrics, rules

router = APIRouter(tags=["dashboard"])


@router.get("/metrics", response_model=dict[str, schemas.Metric])
def get_metrics(window: int = Query(5, ge=1, le=metrics.MAX_WINDOW)):
    """window is in minutes."""
    return metrics.snapshot(window)


@router.get("/services", response_model=list[schemas.ServiceOut])
def get_services(db: Session = Depends(get_db)):
    return db.scalars(select(tables.Service).order_by(tables.Service.name)).all()


@router.get("/alerts", response_model=list[schemas.AlertOut])
def get_alerts(
    status: Literal["firing", "resolved"] | None = None,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = select(tables.Alert).order_by(
        tables.Alert.status, tables.Alert.created_at.desc()  # firing first
    )
    if status:
        query = query.where(tables.Alert.status == status)
    return db.scalars(query.limit(limit)).all()


@router.get("/alert-rules", response_model=list[schemas.RuleOut])
def get_alert_rules():
    return [
        r._asdict() | {"source": "real" if r.service == "host" else "simulated"}
        for r in rules.RULES
    ]


@router.get("/deployments", response_model=list[schemas.DeploymentOut])
def get_deployments(
    limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)
):
    query = select(tables.Deployment).order_by(tables.Deployment.deployed_at.desc())
    return db.scalars(query.limit(limit)).all()


@router.get("/logs", response_model=list[schemas.LogOut])
def get_logs(
    level: Literal["INFO", "WARN", "ERROR"] | None = None,
    service: str | None = None,
    q: str | None = Query(None, max_length=100),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    query = select(tables.LogEntry).order_by(tables.LogEntry.created_at.desc())
    if level:
        query = query.where(tables.LogEntry.level == level)
    if service:
        query = query.where(tables.LogEntry.service == service)
    if q:
        query = query.where(tables.LogEntry.message.icontains(q, autoescape=True))
    return db.scalars(query.limit(limit)).all()
