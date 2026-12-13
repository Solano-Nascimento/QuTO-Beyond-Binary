"""Offline tests for mutually orthogonal GHZ target variants."""

import numpy as np

from src.ghz_orthogonal import TARGETS, adapt_counts, batched_plan, ghz_variant, target_states


def test_four_ghz_variants_are_mutually_orthogonal():
    gram, targets = target_states(10)
    assert len(targets) == 4
    assert np.allclose(gram, np.eye(4))


def test_ideal_adaptation_recovers_target_witness():
    for n in (5,10):
        for target in TARGETS:
            z = {format(int(target.flip),f"0{n}b"):512,
                 format((1<<n)-1-int(target.flip),f"0{n}b"):512}
            x = {format(int(target.minus),f"0{n}b"):1024}
            assert adapt_counts(z,x,n,target).fidelity_lower_bound == 1
            wrong = {format(int(not target.minus),f"0{n}b"):1024}
            assert adapt_counts(z,wrong,n,target).fidelity_lower_bound == 0


def test_batched_orthogonal_plan_is_one_job_per_repetition():
    plan = batched_plan(n=10, runs=10, shots_per_setting=1024)
    assert plan["jobs"] == 10
    assert plan["circuits_per_job"] == 8
    assert plan["total_shots"] == 81920
    assert plan["submission"] == "disabled"
