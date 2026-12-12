"""Offline checks for random stabilizer sampling."""
from math import log, sqrt

import pytest
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector

from src.cluster import create_linear_cluster
from src.cluster_random import random_settings, random_score, signed_term
from src.cluster_witness import cluster_stabilizer_terms


@pytest.mark.parametrize("n", [2, 3, 5, 6])
def test_matches_full_group(n):
    assert set(signed_term(n, m) for m in range(2**n)) == set(cluster_stabilizer_terms(n))


def test_ideal_and_validation():
    state = create_linear_cluster(5, parallel=True)
    settings = random_settings(state, 64, 42, 16)
    assert len({s['info']['mask'] for s in settings}) < 64
    counts = AerSimulator(method="stabilizer").run(
        [s["circuit"] for s in settings], shots=16, seed_simulator=451).result().get_counts()
    row = random_score(settings, counts)
    assert row["score"] == 1 and row["se"] == 0
    assert row["lower"] == pytest.approx(1-sqrt(2*log(20)/64))
    with pytest.raises(ValueError):
        random_score(settings, counts[:-1])
    with pytest.raises(ValueError):
        random_score(settings, [{"00000": 12}]*64)


def test_pure_state_full_average():
    state = create_linear_cluster(5)
    state.ry(.8, 2)
    settings = random_settings(state, 512, 58, 64)
    unique = {s["info"]["mask"]: s for s in settings}
    assert len(unique) == 32
    values = []
    for s in unique.values():
        psi = Statevector(s["circuit"].remove_final_measurements(inplace=False))
        term = s["info"]["pauli"]
        for bits, p in psi.probabilities_dict().items():
            parity = sum(b=="1" and t!="I" for b,t in zip(bits[::-1],term))
            values.append(p * s["info"]["sign"] * (-1)**parity)
    fidelity = abs(Statevector(create_linear_cluster(5)).inner(Statevector(state)))**2
    assert sum(values)/32 == pytest.approx(fidelity)
