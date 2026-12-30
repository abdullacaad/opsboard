from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

Source = Literal["real", "simulated"]


class Record(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    service: str
    source: Source = "simulated"


class ServiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    status: Literal["healthy", "degraded", "down"]
    uptime_percent: float
    latency_ms: float
    source: Source = "simulated"


class AlertOut(Record):
    severity: Literal["info", "warning", "critical"]
    status: Literal["firing", "resolved"]
    message: str
    created_at: datetime


class RuleOut(BaseModel):
    metric: str
    service: str
    severity: str
    threshold: float
    message: str
    source: Source


class DeploymentOut(Record):
    version: str
    status: Literal["success", "failed", "rolled_back"]
    duration_seconds: int
    deployed_at: datetime


class LogOut(Record):
    level: Literal["INFO", "WARN", "ERROR"]
    message: str
    created_at: datetime


class Point(BaseModel):
    timestamp: datetime
    value: float


class Metric(BaseModel):
    source: Source
    unit: str
    current: float
    history: list[Point]
