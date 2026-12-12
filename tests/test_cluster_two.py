"""Offline cluster certification, native compilation and submission safeguards."""
from unittest.mock import Mock

import numpy as np
import pytest
from iqm.qiskit_iqm import IQMFakeAphrodite
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Pauli, Statevector, random_density_matrix
from qiskit_aer import AerSimulator

from src.cluster import create_linear_cluster
from src.cluster_witness import cluster_stabilizer_terms
from src.cluster_two import estimate, measurements
from src.cluster_emerald import choose
from src.cluster_pilot import prepare, submit_one


def test_exact_projectors():
    target = Statevector(create_linear_cluster())
    for rho in [DensityMatrix(target), DensityMatrix.from_label("00000"),
                random_density_matrix(32, seed=13),
                DensityMatrix(.8*DensityMatrix(target).data + .2*np.eye(32)/32)]:
        full = sum(sign*rho.expectation_value(Pauli("".join(term[::-1]))).real
                   for sign, term in cluster_stabilizer_terms())/32
        assert full == pytest.approx((target.data.conj() @ rho.data @ target.data).real)
        probabilities = []
        for color, c in enumerate(measurements(QuantumCircuit(5))):
            probs = rho.evolve(c.remove_final_measurements(inplace=False)).probabilities()
            passed = 0
            for i, p in enumerate(probs):
                one = {f"{i:05b}": 1}
                passed += p * estimate(one, one, 5).probabilities[color]
            probabilities.append(passed)
        score = sum(probabilities)-1
        print("Full / two-color", full, score)
        assert score <= full + 1e-10
        if full > .99:
            assert score == pytest.approx(1)


def test_sampling():
    for n in (4, 5, 20, 54):
        result = AerSimulator(method="stabilizer").run(
            measurements(create_linear_cluster(n)), shots=128, seed_simulator=42).result()
        assert estimate(*result.get_counts(), n).score == 1
    e = estimate({"0000": 3, "0001": 1}, {"0000": 6}, 4)
    assert e.probabilities == (.75, 1.) and e.shots == (4, 6)
    with pytest.raises(ValueError):
        estimate({}, {"00": 2}, 2)


@pytest.mark.parametrize("n", [5, 10, 15])
def test_parallel_cluster(n):
    baseline = create_linear_cluster(n)
    packed = create_linear_cluster(n, parallel=True)
    assert packed.count_ops()["cz"] == n-1
    assert packed.depth() == 3
    assert Statevector(baseline).equiv(Statevector(packed))


def test_two_sizes_one_job(tmp_path):
    backend = Mock()
    result = backend.run.return_value.result.return_value
    result.results = [Mock(calibration_set_id="cal")]*4
    result.get_counts.return_value = [{"0"*10: 32}]*2 + [{"0"*15: 32}, {"0"*15: 31, "0"*13+"10": 1}]
    plan = dict(target="emerald", shots=32, live_calibration="cal",
                experiments=[dict(layout=list(range(n))) for n in (10, 15)])
    circuits = [c for n in (10, 15) for c in measurements(create_linear_cluster(n, parallel=True))]
    scores = submit_one(backend, circuits, plan, tmp_path/"pair", execute=True)
    backend.run.assert_called_once_with(circuits, shots=32)
    assert scores["10"]["score"] == 1
    assert scores["15"]["score"] == 31/32


def test_native_path():
    backend = IQMFakeAphrodite()
    backend.run = Mock(side_effect=AssertionError("unexpected submission"))
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    edges = {(names[i], names[j]): 0 for i, j in backend.coupling_map.get_edges()}
    layout = choose(dict.fromkeys(names, (0,0,0)), edges, 5)
    _, plan = prepare(backend, layout)
    assert len(plan["settings"]) == 2
    assert all(s["two_qubit_gate_count"] == 4 for s in plan["settings"])
    with pytest.raises(ValueError):
        prepare(backend, ["QB1"]*5)


def test_guard_and_partial_record(tmp_path):
    backend = Mock()
    plan = dict(target="emerald", layout=["QB1", "QB2"], shots=32, live_calibration="cal")
    folder = tmp_path / "pilot"
    with pytest.raises(RuntimeError):
        submit_one(backend, [1,2], plan, folder)
    backend.run.assert_not_called()
    job = backend.run.return_value
    job.job_id.return_value = "mock-id"
    result = job.result.return_value
    result.results = [Mock(calibration_set_id="cal")]*2
    result.get_counts.return_value = [{"00": 32}, {"00": 31}]
    with pytest.raises(ValueError):
        submit_one(backend, [1,2], plan, folder, execute=True)
    assert (folder/"raw.json").exists() and (folder/"job.json").exists()
    assert not (folder/"estimate.json").exists()
    result.get_counts.return_value = [{"00": 32}]*2
    assert submit_one(backend, [1,2], plan, tmp_path/"ok", execute=True).score == 1
