"""Offline tests for the dynamical-decoupling preflight."""

from src.hardware.dd_preflight import dd_preflight


def test_dd_preflight_replaces_idle_delays():
    report = dd_preflight(n=14, idle_ns=100)
    assert report["baseline_delays"] > 0
    assert report["dd_x_gates"] > 0
    assert report["submission"] == "disabled"
