"""OpsBoard — Interactive DevOps Operations Console (Streamlit Frontend).

Replaces the legacy React frontend while preserving compatibility with the
existing FastAPI backend:
  - GET /api/health
  - GET /api/metrics?window=1-60
  - GET /api/services
  - GET /api/alerts?status=&limit=
  - GET /api/alert-rules
  - GET /api/deployments?limit=
  - GET /api/logs?level=&service=&q=&limit=

Gracefully falls back to clearly labelled simulated/demo data when the API
is unreachable. Configure backend URL with env var API_BASE_URL
(default: http://localhost:8000).
"""

from __future__ import annotations

import os
import random
from datetime import datetime, timedelta, timezone
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

# ---------------------------------------------------------------------------
# Page & Theme Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="OpsBoard — DevOps Operations Console",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")
REQUEST_TIMEOUT = float(os.getenv("API_TIMEOUT_SECONDS", "3.0"))

# Reference palette (dark industrial console with teal->amber hero & blue bars)
BAR_BLUE = "#3B82F6"
BAR_BLUE_DARK = "#1D4ED8"
BAR_BLUE_LIGHT = "#60A5FA"
CARD_BG = "#111827"
CARD_BORDER = "#1F2937"
TEXT_MUTED = "#9CA3AF"
TEXT_PRIMARY = "#F9FAFB"
ACCENT_RED = "#DC2626"
ACCENT_GREEN = "#10B981"
ACCENT_AMBER = "#F59E0B"

st.markdown(
    """
    <style>
    /* Main app canvas */
    .stApp {
        background-color: #0B1120;
        color: #F3F4F6;
    }
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
        border-right: 1px solid #1E293B;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background-color: #DC2626 !important;
        border: 1px solid #EF4444 !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em;
        border-radius: 6px;
        width: 100%;
        padding: 0.55rem 1rem;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background-color: #B91C1C !important;
        border-color: #F87171 !important;
    }
    /* Hero Banner: dark teal/green to amber */
    .hero-banner {
        background: linear-gradient(105deg, #064E3B 0%, #0F766E 38%, #1E3A5F 62%, #92400E 88%, #D97706 100%);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 10px;
        padding: 1.25rem 1.75rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0 0 0.25rem 0;
        letter-spacing: -0.01em;
    }
    .hero-subtitle {
        font-size: 0.92rem;
        color: #E5E7EB;
        margin: 0;
        opacity: 0.94;
    }
    .mode-badge-live {
        display: inline-block;
        background: rgba(16, 185, 129, 0.22);
        border: 1px solid #10B981;
        color: #A7F3D0;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        margin-top: 0.55rem;
    }
    .mode-badge-demo {
        display: inline-block;
        background: rgba(245, 158, 11, 0.22);
        border: 1px solid #F59E0B;
        color: #FDE68A;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        margin-top: 0.55rem;
    }
    /* KPI Cards */
    .kpi-card {
        background-color: #111827;
        border: 1px solid #1F2937;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.22);
    }
    .kpi-label {
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #9CA3AF;
        margin-bottom: 0.25rem;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #F9FAFB;
        line-height: 1.15;
    }
    .kpi-delta-good {
        font-size: 0.78rem;
        color: #34D399;
        margin-top: 0.2rem;
    }
    .kpi-delta-warn {
        font-size: 0.78rem;
        color: #FBBF24;
        margin-top: 0.2rem;
    }
    .kpi-delta-bad {
        font-size: 0.78rem;
        color: #F87171;
        margin-top: 0.2rem;
    }
    /* Section headers */
    .section-header {
        font-size: 0.92rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #CBD5E1;
        border-bottom: 1px solid #1E293B;
        padding-bottom: 0.35rem;
        margin: 0.75rem 0 0.6rem 0;
    }
    .block-container {
        padding-top: 1.1rem;
        padding-bottom: 2rem;
        max-width: 100%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Simulated / Demo Data Generator (used ONLY when FastAPI is unreachable)
# ---------------------------------------------------------------------------
def _generate_demo_bundle(window: int, seed: int) -> dict[str, Any]:
    """Generate realistic, deterministic simulated data for OpsBoard."""
    rng = random.Random(seed)
    now = datetime.now(timezone.utc)

    services = [
        {"name": "api-gateway", "env": "prod", "status": "up", "rps": 1420, "error_rate": 0.42, "p95_ms": 68, "uptime_pct": 99.98, "version": "v2.14.1", "owner": "platform"},
        {"name": "auth-service", "env": "prod", "status": "up", "rps": 890, "error_rate": 0.18, "p95_ms": 44, "uptime_pct": 99.99, "version": "v3.4.0", "owner": "identity"},
        {"name": "billing-worker", "env": "prod", "status": "degraded", "rps": 310, "error_rate": 3.85, "p95_ms": 412, "uptime_pct": 99.12, "version": "v1.9.7", "owner": "finops"},
        {"name": "orders-api", "env": "prod", "status": "up", "rps": 760, "error_rate": 0.74, "p95_ms": 115, "uptime_pct": 99.94, "version": "v4.2.3", "owner": "commerce"},
        {"name": "search-indexer", "env": "staging", "status": "up", "rps": 480, "error_rate": 0.91, "p95_ms": 182, "uptime_pct": 99.71, "version": "v2.0.5-rc2", "owner": "search"},
        {"name": "notification-hub", "env": "staging", "status": "down", "rps": 0, "error_rate": 100.0, "p95_ms": 0, "uptime_pct": 94.30, "version": "v1.5.2", "owner": "messaging"},
        {"name": "telemetry-ingest", "env": "dev", "status": "up", "rps": 2150, "error_rate": 0.31, "p95_ms": 53, "uptime_pct": 99.89, "version": "v0.18.4", "owner": "obs"},
    ]

    # Slightly jitter values on manual refresh / re-score
    for svc in services:
        if svc["status"] != "down":
            svc["rps"] = max(10, int(svc["rps"] * rng.uniform(0.92, 1.08)))
            svc["error_rate"] = round(max(0.05, svc["error_rate"] * rng.uniform(0.85, 1.18)), 2)
            svc["p95_ms"] = max(12, int(svc["p95_ms"] * rng.uniform(0.90, 1.15)))

    metrics = []
    for i in range(window):
        ts = (now - timedelta(minutes=window - 1 - i)).strftime("%H:%M")
        metrics.append(
            {
                "timestamp": ts,
                "request_rate": int(rng.uniform(4800, 7100)),
                "error_rate": round(rng.uniform(0.6, 2.8), 2),
                "p95_ms": int(rng.uniform(95, 220)),
                "by_service": {
                    s["name"]: {
                        "rps": 0 if s["status"] == "down" else max(5, int(s["rps"] * rng.uniform(0.8, 1.2))),
                        "errors": 0 if s["status"] == "down" else max(0, int(s["rps"] * (s["error_rate"] / 100.0) * rng.uniform(0.6, 1.4))),
                        "p95_ms": 0 if s["status"] == "down" else max(15, int(s["p95_ms"] * rng.uniform(0.85, 1.2))),
                    }
                    for s in services
                },
            }
        )

    alerts = [
        {"id": "ALT-4091", "severity": "critical", "status": "firing", "service": "notification-hub", "env": "staging", "rule": "HealthCheckFailed", "summary": "Pod crashloop backoff (3/3 replicas unavailable)", "score": 98, "triggered_at": (now - timedelta(minutes=4)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "ALT-4088", "severity": "high", "status": "firing", "service": "billing-worker", "env": "prod", "rule": "HighErrorRate5xx", "summary": "5xx error rate at 3.85% (threshold 2.0%)", "score": 87, "triggered_at": (now - timedelta(minutes=11)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "ALT-4085", "severity": "medium", "status": "firing", "service": "billing-worker", "env": "prod", "rule": "LatencyP95Spike", "summary": "p95 latency reached 412ms (SLA 250ms)", "score": 74, "triggered_at": (now - timedelta(minutes=16)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "ALT-4079", "severity": "medium", "status": "acknowledged", "service": "orders-api", "env": "prod", "rule": "DBPoolSaturation", "summary": "Connection pool usage at 84%", "score": 63, "triggered_at": (now - timedelta(minutes=29)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "ALT-4072", "severity": "low", "status": "acknowledged", "service": "search-indexer", "env": "staging", "rule": "QueueLagWarning", "summary": "Kafka consumer lag > 15k messages", "score": 48, "triggered_at": (now - timedelta(minutes=43)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "ALT-4064", "severity": "high", "status": "resolved", "service": "api-gateway", "env": "prod", "rule": "RateLimitBurst", "summary": "Upstream 429 burst mitigated by autoscaler", "score": 22, "triggered_at": (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "ALT-4058", "severity": "low", "status": "resolved", "service": "auth-service", "env": "prod", "rule": "CertExpiryNotice", "summary": "TLS certificate renewed automatically", "score": 12, "triggered_at": (now - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M UTC")},
    ]

    alert_rules = [
        {"id": "R-01", "name": "HealthCheckFailed", "metric": "up == 0", "threshold": "1m", "severity": "critical", "enabled": True},
        {"id": "R-02", "name": "HighErrorRate5xx", "metric": "error_rate_pct", "threshold": "> 2.0%", "severity": "high", "enabled": True},
        {"id": "R-03", "name": "LatencyP95Spike", "metric": "p95_latency_ms", "threshold": "> 250ms", "severity": "medium", "enabled": True},
        {"id": "R-04", "name": "DBPoolSaturation", "metric": "db_pool_pct", "threshold": "> 80%", "severity": "medium", "enabled": True},
        {"id": "R-05", "name": "QueueLagWarning", "metric": "consumer_lag", "threshold": "> 15000", "severity": "low", "enabled": True},
    ]

    deployments = [
        {"id": "DEP-912", "service": "api-gateway", "env": "prod", "version": "v2.14.1", "strategy": "canary", "status": "succeeded", "author": "m.chen", "deployed_at": (now - timedelta(minutes=22)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "DEP-911", "service": "billing-worker", "env": "prod", "version": "v1.9.7", "strategy": "rolling", "status": "degraded", "author": "a.patel", "deployed_at": (now - timedelta(minutes=54)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "DEP-910", "service": "orders-api", "env": "prod", "version": "v4.2.3", "strategy": "blue-green", "status": "succeeded", "author": "j.rodriguez", "deployed_at": (now - timedelta(hours=2, minutes=10)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "DEP-909", "service": "notification-hub", "env": "staging", "version": "v1.5.2", "strategy": "rolling", "status": "failed", "author": "k.nakamura", "deployed_at": (now - timedelta(hours=2, minutes=48)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "DEP-908", "service": "search-indexer", "env": "staging", "version": "v2.0.5-rc2", "strategy": "canary", "status": "succeeded", "author": "s.kowalski", "deployed_at": (now - timedelta(hours=3, minutes=30)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "DEP-907", "service": "telemetry-ingest", "env": "dev", "version": "v0.18.4", "strategy": "rolling", "status": "succeeded", "author": "d.okafor", "deployed_at": (now - timedelta(hours=4, minutes=12)).strftime("%Y-%m-%d %H:%M UTC")},
        {"id": "DEP-906", "service": "auth-service", "env": "prod", "version": "v3.4.0", "strategy": "blue-green", "status": "succeeded", "author": "m.chen", "deployed_at": (now - timedelta(hours=5, minutes=40)).strftime("%Y-%m-%d %H:%M UTC")},
    ]

    log_templates = [
        ("ERROR", "notification-hub", "staging", "Failed to bind RabbitMQ channel: connection refused (attempt 5/5)"),
        ("ERROR", "billing-worker", "prod", "Upstream Stripe webhook timeout after 5000ms (invoice_id=inv_88412)"),
        ("WARN", "billing-worker", "prod", "Retry queue depth elevated: 418 pending jobs"),
        ("WARN", "orders-api", "prod", "PostgreSQL pool utilization reached 84% (42/50 active connections)"),
        ("INFO", "api-gateway", "prod", "Canary weight shifted to 100% for revision v2.14.1"),
        ("INFO", "auth-service", "prod", "JWKS key rotation completed in 18ms"),
        ("WARN", "search-indexer", "staging", "Shard rebalance delayed due to disk watermark (78%)"),
        ("INFO", "telemetry-ingest", "dev", "Batch flush complete: 14,208 spans ingested in 42ms"),
        ("DEBUG", "api-gateway", "prod", "GET /v2/healthz 200 OK (1.4ms)"),
        ("ERROR", "orders-api", "prod", "Deadlock detected while updating order_items row lock — retrying"),
        ("INFO", "auth-service", "prod", "Token introspection cache hit ratio: 96.4%"),
        ("DEBUG", "telemetry-ingest", "dev", "Compression ratio gzip=4.1x for metrics payload"),
    ]
    logs = []
    for idx in range(40):
        lvl, svc, env, msg = log_templates[idx % len(log_templates)]
        logs.append(
            {
                "timestamp": (now - timedelta(seconds=idx * 27)).strftime("%Y-%m-%d %H:%M:%S UTC"),
                "level": lvl,
                "service": svc,
                "env": env,
                "message": msg,
            }
        )

    return {
        "health": {"status": "demo", "mode": "simulated", "timestamp": now.isoformat()},
        "services": services,
        "metrics": metrics,
        "alerts": alerts,
        "alert_rules": alert_rules,
        "deployments": deployments,
        "logs": logs,
    }


# ---------------------------------------------------------------------------
# FastAPI Client Helpers
# ---------------------------------------------------------------------------
def _api_get(path: str, params: dict[str, Any] | None = None) -> tuple[Any | None, str | None]:
    """Perform a safe GET against API_BASE_URL."""
    url = f"{API_BASE_URL}{path}"
    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json(), None
    except requests.RequestException as exc:
        return None, str(exc)


def load_ops_data(
    window: int,
    alert_status: str,
    log_level: str,
    log_service: str,
    log_query: str,
    refresh_seed: int,
) -> tuple[dict[str, Any], bool, str]:
    """Fetch live data from FastAPI; fall back to clearly labelled demo data."""
    health, err = _api_get("/api/health")
    if err is not None or health is None:
        return _generate_demo_bundle(window=window, seed=refresh_seed), False, (err or "API unreachable")

    metrics, _ = _api_get("/api/metrics", params={"window": max(1, min(60, int(window)))})
    services, _ = _api_get("/api/services")
    alert_params: dict[str, Any] = {"limit": 100}
    if alert_status in ("firing", "resolved"):
        alert_params["status"] = alert_status
    alerts, _ = _api_get("/api/alerts", params=alert_params)
    alert_rules, _ = _api_get("/api/alert-rules")
    deployments, _ = _api_get("/api/deployments", params={"limit": 100})
    log_params: dict[str, Any] = {"limit": 200}
    if log_level in ("INFO", "WARN", "ERROR"):
        log_params["level"] = log_level
    if log_service != "All services":
        log_params["service"] = log_service
    if log_query:
        log_params["q"] = log_query
    logs, _ = _api_get("/api/logs", params=log_params)

    demo = _generate_demo_bundle(window=window, seed=refresh_seed)
    # Normalise the real FastAPI shapes to the console's row shapes.
    # /api/metrics is {metric: {current, history:[{timestamp,value}]}}.
    metric_rows = demo["metrics"]
    if isinstance(metrics, dict) and metrics:
        series = {k: (v.get("history", []) if isinstance(v, dict) else []) for k, v in metrics.items()}
        length = max((len(v) for v in series.values()), default=0)
        if length:
            metric_rows = []
            for i in range(length):
                def val(name, i=i):
                    rows = series.get(name, [])
                    return rows[min(i, len(rows) - 1)]["value"] if rows else 0
                ts_rows = series.get("request_rate") or next((v for v in series.values() if v), [])
                metric_rows.append({
                    "timestamp": str(ts_rows[min(i, len(ts_rows) - 1)]["timestamp"])[11:19] if ts_rows else "",
                    "request_rate": val("request_rate"), "error_rate": val("error_rate"),
                    "p95_ms": val("latency"),
                })
    cur_err = metrics.get("error_rate", {}).get("current", 0) if isinstance(metrics, dict) else 0
    svc_rows = demo["services"]
    if isinstance(services, list) and services:
        svc_rows = [{
            "name": s.get("name", "?"), "env": "prod",
            "status": "up" if s.get("status") == "healthy" else s.get("status", "down"),
            "rps": 0, "error_rate": cur_err, "p95_ms": s.get("latency_ms", 0),
            "uptime_pct": s.get("uptime_percent", 0), "version": s.get("source", ""),
        } for s in services]
    sev_score = {"critical": 95, "warning": 70, "info": 40}
    alert_rows = demo["alerts"]
    if isinstance(alerts, list):
        alert_rows = [{
            "id": a.get("id"), "score": sev_score.get(a.get("severity"), 50),
            "severity": a.get("severity"), "status": a.get("status"),
            "service": a.get("service"), "env": "prod", "rule": a.get("source", ""),
            "summary": a.get("message", ""), "triggered_at": a.get("created_at", ""),
        } for a in alerts]
    dep_rows = demo["deployments"]
    if isinstance(deployments, list):
        dep_rows = [{
            "id": d.get("id"), "service": d.get("service"), "env": "prod",
            "version": d.get("version"), "strategy": d.get("source", ""),
            "status": "failed" if d.get("status") == "failed" else d.get("status"),
            "author": "", "deployed_at": d.get("deployed_at", ""),
        } for d in deployments]
    log_rows = demo["logs"]
    if isinstance(logs, list):
        log_rows = [{
            "timestamp": l.get("created_at", ""), "level": l.get("level"),
            "service": l.get("service"), "env": "prod", "message": l.get("message", ""),
        } for l in logs]
    bundle = {
        "health": health, "metrics": metric_rows, "services": svc_rows,
        "alerts": alert_rows,
        "alert_rules": alert_rules if isinstance(alert_rules, list) else demo["alert_rules"],
        "deployments": dep_rows, "logs": log_rows,
    }
    return bundle, True, ""


# ---------------------------------------------------------------------------
# Plotly Chart Builders (Blue Bars — Dark Reference Style)
# ---------------------------------------------------------------------------
def _apply_dark_layout(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=13, color="#E5E7EB"), x=0.01, y=0.95),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(color="#CBD5E1", size=11),
        margin=dict(l=42, r=14, t=42, b=36),
        height=255,
        xaxis=dict(showgrid=False, linecolor="#1F2937", tickcolor="#374151"),
        yaxis=dict(title=y_title, gridcolor="#1F2937", zerolinecolor="#1F2937"),
        hovermode="x unified",
        showlegend=False,
    )
    return fig


def build_request_rate_chart(metrics_df: pd.DataFrame, selected_service: str) -> go.Figure:
    fig = go.Figure()
    if metrics_df.empty:
        return _apply_dark_layout(fig, "Request Rate (req/min)", "req/min")
    fig.add_trace(
        go.Bar(
            x=metrics_df["timestamp"],
            y=metrics_df["request_rate"],
            marker=dict(color=BAR_BLUE, line=dict(color=BAR_BLUE_LIGHT, width=0.5)),
            name="Requests/min",
        )
    )
    suffix = "" if selected_service == "All services" else f" — {selected_service}"
    return _apply_dark_layout(fig, f"Request Rate{suffix}", "req/min")


def build_error_distribution_chart(svc_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    if svc_df.empty:
        return _apply_dark_layout(fig, "Error Distribution by Service (%)", "Error %")
    df_sorted = svc_df.sort_values("error_rate", ascending=False)
    fig.add_trace(
        go.Bar(
            x=df_sorted["name"],
            y=df_sorted["error_rate"],
            marker=dict(color=BAR_BLUE_LIGHT, line=dict(color=BAR_BLUE_DARK, width=0.6)),
            text=df_sorted["error_rate"].apply(lambda v: f"{v:.1f}%"),
            textposition="outside",
            textfont=dict(color="#CBD5E1", size=10),
        )
    )
    fig.update_layout(uniformtext_minsize=8, uniformtext_mode="hide")
    return _apply_dark_layout(fig, "Error Distribution by Service (%)", "Error %")


def build_deployment_mix_chart(dep_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    if dep_df.empty or "status" not in dep_df.columns:
        return _apply_dark_layout(fig, "Deployment Mix (by Status)", "Count")
    counts = dep_df["status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    fig.add_trace(
        go.Bar(
            x=counts["status"].str.capitalize(),
            y=counts["count"],
            marker=dict(color=BAR_BLUE_DARK, line=dict(color=BAR_BLUE_LIGHT, width=0.8)),
            text=counts["count"],
            textposition="outside",
            textfont=dict(color="#CBD5E1", size=10),
        )
    )
    return _apply_dark_layout(fig, "Deployment Mix (by Status)", "Deploys")


# ---------------------------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------------------------
if "refresh_seed" not in st.session_state:
    st.session_state["refresh_seed"] = 101
if "last_scored_at" not in st.session_state:
    st.session_state["last_scored_at"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")

with st.sidebar:
    st.markdown("### 🛰️ OpsBoard Controls")
    st.caption(f"Backend: `{API_BASE_URL}`")

    env_filter = st.selectbox("Environment", ["All", "prod", "staging", "dev"], index=0)
    window_minutes = st.slider("Metrics Window (minutes)", min_value=1, max_value=60, value=30, step=1)
    alert_status_filter = st.selectbox("Alert Queue Status", ["all", "firing", "acknowledged", "resolved"], index=0)

    st.markdown("---")
    st.markdown("**Drill-Down & Log Filters**")
    log_level_filter = st.selectbox("Log Level", ["ALL", "ERROR", "WARN", "INFO", "DEBUG"], index=0)
    log_search = st.text_input("Log Search Query", placeholder="timeout, pool, canary...")

    st.markdown("---")
    # Red primary action button (reference style)
    if st.button("▶ Refresh / Run Alert Scoring", type="primary", use_container_width=True):
        st.session_state["refresh_seed"] += 1
        st.session_state["last_scored_at"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
        st.rerun()

    st.caption(f"Last scored: `{st.session_state['last_scored_at']}`")


# ---------------------------------------------------------------------------
# Load Data (Live FastAPI or Demo Fallback)
# ---------------------------------------------------------------------------
raw_bundle, is_live, api_err = load_ops_data(
    window=window_minutes,
    alert_status=alert_status_filter,
    log_level=log_level_filter,
    log_service="All services",
    log_query=log_search,
    refresh_seed=st.session_state["refresh_seed"],
)

services_df = pd.DataFrame(raw_bundle["services"])
alerts_df = pd.DataFrame(raw_bundle["alerts"])
deployments_df = pd.DataFrame(raw_bundle["deployments"])
rules_df = pd.DataFrame(raw_bundle["alert_rules"])
logs_df = pd.DataFrame(raw_bundle["logs"])
metrics_raw = raw_bundle["metrics"]

# Populate service selector from loaded data
all_service_names = sorted(services_df["name"].unique().tolist()) if not services_df.empty and "name" in services_df.columns else []
with st.sidebar:
    selected_service = st.selectbox("Service Drill-Down", ["All services"] + all_service_names, index=0)

# Apply environment + service filters consistently across views
if not services_df.empty:
    if env_filter != "All" and "env" in services_df.columns:
        services_df = services_df[services_df["env"] == env_filter]
    if selected_service != "All services" and "name" in services_df.columns:
        services_df = services_df[services_df["name"] == selected_service]

if not alerts_df.empty:
    if env_filter != "All" and "env" in alerts_df.columns:
        alerts_df = alerts_df[alerts_df["env"] == env_filter]
    if alert_status_filter != "all" and "status" in alerts_df.columns:
        alerts_df = alerts_df[alerts_df["status"] == alert_status_filter]
    if selected_service != "All services" and "service" in alerts_df.columns:
        alerts_df = alerts_df[alerts_df["service"] == selected_service]

if not deployments_df.empty:
    if env_filter != "All" and "env" in deployments_df.columns:
        deployments_df = deployments_df[deployments_df["env"] == env_filter]
    if selected_service != "All services" and "service" in deployments_df.columns:
        deployments_df = deployments_df[deployments_df["service"] == selected_service]

if not logs_df.empty:
    if env_filter != "All" and "env" in logs_df.columns:
        logs_df = logs_df[logs_df["env"] == env_filter]
    if selected_service != "All services" and "service" in logs_df.columns:
        logs_df = logs_df[logs_df["service"] == selected_service]
    if log_level_filter != "ALL" and "level" in logs_df.columns:
        logs_df = logs_df[logs_df["level"] == log_level_filter]
    if log_search and "message" in logs_df.columns:
        mask = logs_df["message"].astype(str).str.contains(log_search, case=False, na=False)
        logs_df = logs_df[mask]

# Transform metrics time series for selected service
metrics_rows = []
for point in metrics_raw:
    if selected_service != "All services" and isinstance(point.get("by_service"), dict):
        svc_pt = point["by_service"].get(selected_service, {})
        metrics_rows.append(
            {
                "timestamp": point.get("timestamp", ""),
                "request_rate": svc_pt.get("rps", 0),
                "error_rate": 0.0,
                "p95_ms": svc_pt.get("p95_ms", 0),
            }
        )
    else:
        metrics_rows.append(
            {
                "timestamp": point.get("timestamp", ""),
                "request_rate": point.get("request_rate", point.get("rps", 0)),
                "error_rate": point.get("error_rate", 0.0),
                "p95_ms": point.get("p95_ms", 0),
            }
        )
metrics_df = pd.DataFrame(metrics_rows)


# ---------------------------------------------------------------------------
# Hero Banner (Dark Teal/Green -> Amber)
# ---------------------------------------------------------------------------
mode_html = (
    '<span class="mode-badge-live">● LIVE API CONNECTED</span>'
    if is_live
    else f'<span class="mode-badge-demo">▲ SIMULATED / DEMO DATA — API unreachable ({api_err[:55]})</span>'
)
st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-title">OpsBoard — DevOps Operations Console</div>
        <div class="hero-subtitle">Real-time service health, alert priority scoring, deployment telemetry, and log diagnostics.</div>
        {mode_html}
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# KPI Metric Cards Row
# ---------------------------------------------------------------------------
total_svcs = len(services_df)
up_svcs = int((services_df["status"] == "up").sum()) if not services_df.empty and "status" in services_df.columns else 0
avg_err = float(services_df["error_rate"].mean()) if not services_df.empty and "error_rate" in services_df.columns else 0.0
p95_lat = int(services_df["p95_ms"].quantile(0.95)) if not services_df.empty and "p95_ms" in services_df.columns else 0
deploys_today = len(deployments_df)

k1, k2, k3, k4 = st.columns(4)
with k1:
    cls = "kpi-delta-good" if up_svcs == total_svcs and total_svcs > 0 else "kpi-delta-warn"
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Services Up</div>
            <div class="kpi-value">{up_svcs} / {total_svcs}</div>
            <div class="{cls}">Environment: {env_filter}</div>
        </div>""",
        unsafe_allow_html=True,
    )
with k2:
    cls = "kpi-delta-good" if avg_err < 1.0 else ("kpi-delta-warn" if avg_err < 3.0 else "kpi-delta-bad")
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Error Rate</div>
            <div class="kpi-value">{avg_err:.2f}%</div>
            <div class="{cls}">Window: last {window_minutes}m</div>
        </div>""",
        unsafe_allow_html=True,
    )
with k3:
    cls = "kpi-delta-good" if p95_lat < 150 else ("kpi-delta-warn" if p95_lat < 300 else "kpi-delta-bad")
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">p95 Latency</div>
            <div class="kpi-value">{p95_lat} ms</div>
            <div class="{cls}">Scope: {selected_service}</div>
        </div>""",
        unsafe_allow_html=True,
    )
with k4:
    failed_deps = int((deployments_df["status"] == "failed").sum()) if not deployments_df.empty and "status" in deployments_df.columns else 0
    cls = "kpi-delta-good" if failed_deps == 0 else "kpi-delta-bad"
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Deploys Today</div>
            <div class="kpi-value">{deploys_today}</div>
            <div class="{cls}">Failed: {failed_deps}</div>
        </div>""",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Dense Multi-Column Charts Row (Blue Bars)
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header">Telemetry & Deployment Charts</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns([1.25, 1.0, 0.9])
with c1:
    st.plotly_chart(build_request_rate_chart(metrics_df, selected_service), use_container_width=True, config={"displayModeBar": False})
with c2:
    st.plotly_chart(build_error_distribution_chart(services_df), use_container_width=True, config={"displayModeBar": False})
with c3:
    st.plotly_chart(build_deployment_mix_chart(deployments_df), use_container_width=True, config={"displayModeBar": False})


# ---------------------------------------------------------------------------
# Priority Alert Queue & Service Inventory (Dense 2-Column Layout)
# ---------------------------------------------------------------------------
left_col, right_col = st.columns([1.35, 1.0])
with left_col:
    st.markdown('<div class="section-header">Priority Alert Queue</div>', unsafe_allow_html=True)
    if alerts_df.empty:
        st.info("No alerts match the current filters.")
    else:
        display_cols = [c for c in ["id", "score", "severity", "status", "service", "rule", "summary", "triggered_at"] if c in alerts_df.columns]
        sorted_alerts = alerts_df.sort_values("score", ascending=False) if "score" in alerts_df.columns else alerts_df
        st.dataframe(sorted_alerts[display_cols], use_container_width=True, hide_index=True, height=250)

with right_col:
    st.markdown('<div class="section-header">Service Inventory</div>', unsafe_allow_html=True)
    if services_df.empty:
        st.info("No services match the current filters.")
    else:
        svc_cols = [c for c in ["name", "env", "status", "rps", "error_rate", "p95_ms", "version"] if c in services_df.columns]
        st.dataframe(services_df[svc_cols], use_container_width=True, hide_index=True, height=250)


# ---------------------------------------------------------------------------
# Log Viewer & Alert Rules / Deployments Tabs
# ---------------------------------------------------------------------------
tab_logs, tab_deps, tab_rules = st.tabs(["📜 Log Viewer", "🚀 Recent Deployments", "📏 Alert Rules"])

with tab_logs:
    if logs_df.empty:
        st.info("No logs match your level/search/service filters.")
    else:
        log_cols = [c for c in ["timestamp", "level", "service", "env", "message"] if c in logs_df.columns]
        st.dataframe(logs_df[log_cols], use_container_width=True, hide_index=True, height=260)

with tab_deps:
    if deployments_df.empty:
        st.info("No deployments match the current filters.")
    else:
        dep_cols = [c for c in ["id", "service", "env", "version", "strategy", "status", "author", "deployed_at"] if c in deployments_df.columns]
        st.dataframe(deployments_df[dep_cols], use_container_width=True, hide_index=True, height=260)

with tab_rules:
    if rules_df.empty:
        st.info("No alert rules returned.")
    else:
        st.dataframe(rules_df, use_container_width=True, hide_index=True, height=220)
