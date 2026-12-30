"""Smoke tests for OpsBoard Streamlit demo data and chart builders."""

import pandas as pd
import sys
from pathlib import Path

import importlib.util
_spec = importlib.util.spec_from_file_location(
    "opsboard_streamlit_app",
    Path(__file__).resolve().parent.parent / "streamlit_app" / "app.py",
)
app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(app)


def test_demo_bundle_structure():
    bundle = app._generate_demo_bundle(window=15, seed=42)
    assert len(bundle["metrics"]) == 15
    assert len(bundle["services"]) >= 1
    assert len(bundle["alerts"]) >= 1
    assert len(bundle["alert_rules"]) >= 1
    assert len(bundle["deployments"]) >= 1
    assert len(bundle["logs"]) >= 1


def test_charts_build_without_error():
    bundle = app._generate_demo_bundle(window=10, seed=7)
    metrics_df = pd.DataFrame(bundle["metrics"])
    svc_df = pd.DataFrame(bundle["services"])
    dep_df = pd.DataFrame(bundle["deployments"])

    fig1 = app.build_request_rate_chart(metrics_df, "All services")
    fig2 = app.build_error_distribution_chart(svc_df)
    fig3 = app.build_deployment_mix_chart(dep_df)

    assert len(fig1.data) == 1
    assert len(fig2.data) == 1
    assert len(fig3.data) == 1
