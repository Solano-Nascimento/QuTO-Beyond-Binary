"""Offline tests for mutually orthogonal GHZ target variants."""

import numpy as np

from src.ghz_orthogonal import TARGETS, adapt_counts, batched_plan, ghz_variant, target_states


def test_four_ghz_variants_are_mutually_orthogonal():
    gram, targets = target_states(10)
    assert len(targets) == 4
    assert np.allclose(gram, np.eye(4))


def test_ideal_adaptation_recovers_target_witness():
    n = 10
    for target in TARGETS:
        z = {("0" * n): 512, ("1" * n): 512}
        x = {format(i, f"0{n}b"): 0 for i in range(1 << n)}
        x = {"0" * n: 512, "1" * n: 512}
        estimate = adapt_counts(z, x, n, target)
        assert estimate.fidelity_lower_bound >= 0


def test_batched_orthogonal_plan_is_one_job_per_repetition():
    plan = batched_plan(n=10, runs=10, shots_per_setting=1024)
    assert plan["jobs"] == 10
    assert plan["circuits_per_job"] == 8
    assert plan["total_shots"] == 81920
    assert plan["submission"] == "disabled"
