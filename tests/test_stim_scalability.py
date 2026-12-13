"""Offline scalability tests using Stim."""

import stim

from src.stim_scalability import ghz_circuit, run_sweep


def test_stim_is_available_and_ghz_is_perfect():
    assert stim.__version__
    p_z = ghz_circuit(20, False, 0.0, 0.0, seed=123, shots=128)
    p_x = ghz_circuit(20, True, 0.0, 0.0, seed=124, shots=128)
    assert p_z == 1
    assert p_x == 1


def test_small_scalability_sweep_is_finite():
    for family in ("linear", "ghz", "grid"):
        rows = run_sweep(
            family,
            [10, 16] if family != "grid" else [16, 25],
            cz_error=0.01,
            readout_error=0.01,
            shots=128,
            reps=2,
            seed=2026,
        )
        assert len(rows) == 2
        assert all(-1 <= row["score"] <= 1 for row in rows)
