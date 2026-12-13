"""Offline test for the 2D Garnet cluster preflight."""

from src.hardware.cluster_2d_garnet import build_settings


def test_3x3_garnet_preflight_is_native_and_batched():
    plan = build_settings(3, 3)
    assert plan["n"] == 9
    assert plan["native_cz"] == 12
    assert plan["routing_cz"] == 0
    assert plan["circuits"] == 2
    assert plan["shots_per_circuit"] == 4096
    assert plan["total_shots"] == 8192
    assert plan["submission"] == "disabled"
