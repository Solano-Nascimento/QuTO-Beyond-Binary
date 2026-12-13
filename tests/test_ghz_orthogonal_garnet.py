"""Offline test for the orthogonal GHZ Garnet preflight."""

from src.hardware.ghz_orthogonal_garnet import build_settings


def test_four_target_plan_has_one_batched_job_shape():
    plan = build_settings(n=10)
    assert plan["targets"] == ["plus", "minus", "flipped_plus", "flipped_minus"]
    assert plan["circuits"] == 8
    assert plan["jobs"] == 10
    assert plan["total_shots"] == 81920
    assert set(plan["routing_cz"]) == {0}
    assert plan["submission"] == "disabled"
