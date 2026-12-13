"""Exact path and cut checks, plus offline IQM payload and restart tests."""
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import pytest
from iqm.iqm_client import CircuitJobDefinition
from iqm.qiskit_iqm import IQMFakeAphrodite
from iqm.qiskit_iqm.iqm_provider import IQMBackend
from qiskit_aer import AerSimulator

from src.cluster import create_linear_cluster
from src.cluster_packing import evaluate, packing, weight
from src.cluster_pilot import extend_cluster21, prepare, submit_one
from src.cluster_scale_pilot import CAL, layouts, read, save
from src.cluster_scale_series import PILOT, analyze, audit, execute, frozen, validate
from src.cluster_two import estimate, measurements
from src.graph_state import (
    bipartition,
    evaluate_graph_state,
    graph_state,
    graph_state_measurements,
    stabilizer_generators,
)
from src.graph_state import (
    random_graph_state_settings,
    random_graph_state_score,
    signed_graph_term,
)


def test_bipartite_graph_state_generalization():
    star = [(0, i) for i in range(1, 5)]
    even, odd = bipartition(5, star)
    assert set(even) == {0}
    assert set(odd) == {1, 2, 3, 4}
    state = graph_state(5, star)
    pair = graph_state_measurements(5, star)
    assert state.num_qubits == 5
    assert len(pair) == 2
    assert len(stabilizer_generators(5, star)) == 5

    raw = AerSimulator(method="stabilizer").run(pair, shots=512, seed_simulator=123).result()
    bound = evaluate_graph_state(*raw.get_counts(), 5, star)
    assert bound.score == pytest.approx(1)
    assert bound.lower95 > .5


def test_path_matches_linear_cluster_and_star_is_valid():
    path_edges = [(i, i + 1) for i in range(4)]
    star_edges = [(0, i) for i in range(1, 5)]

    for edges in (path_edges, star_edges):
        pair = graph_state_measurements(5, edges)
        raw = AerSimulator(method="stabilizer").run(pair, shots=256, seed_simulator=321).result()
        bound = evaluate_graph_state(*raw.get_counts(), 5, edges)
        assert bound.score == pytest.approx(1)

    with pytest.raises(ValueError, match="bipartite"):
        bipartition(3, [(0, 1), (1, 2), (2, 0)])


def test_random_graph_state_settings_preserve_masks_and_signs():
    path_edges = [(i, i + 1) for i in range(4)]
    settings = random_graph_state_settings(5, path_edges, 16, seed=1234, shots=32)
    assert len(settings) == 16
    assert all(setting["shots"] == 32 for setting in settings)
    for setting in settings:
        sign, term = signed_graph_term(5, path_edges, setting["info"]["mask"])
        assert sign == setting["info"]["sign"]
        assert "".join(term) == setting["info"]["pauli"]

    raw = AerSimulator(method="stabilizer").run(
        [setting["circuit"] for setting in settings],
        shots=32,
        seed_simulator=4321,
    ).result()
    counts = raw.get_counts()
    row = random_graph_state_score(settings, counts)
    assert row["score"] == pytest.approx(1)
    assert row["lower"] <= 1


def test_weights_and_threshold():
    assert [weight(k) for k in range(4)] == [1, 0, 1/3, 3/7]
    assert packing({0, 2}) == 1 and packing({0, 2, 4}) == 2
    # Dephasing an endpoint destroys entanglement across the endpoint cut.
    z = {"00000": 64, "00001": 64}
    ok = {"00000": 128}
    for half in [True, False]:
        assert evaluate(z, ok, 5, half_credit=half).score == .5
    # A graph-basis vector orthogonal to the target may get half credit.
    disjoint = {"10001": 128}
    assert estimate(disjoint, ok, 5).score == 0
    assert evaluate(disjoint, ok, 5, half_credit=True).score == .5
    assert evaluate(disjoint, ok, 5).score == pytest.approx(1/3)
    assert evaluate({"00101": 128}, ok, 5, half_credit=True).score == 0
    for bad in [{}, {"000": 12}, {"00000": -1}, {"00000": True}]:
        with pytest.raises(ValueError):
            evaluate(bad, ok, 5, half_credit=True)


def test_ideal_paths():
    for n in (2, 5, 20, 21, 22):
        pair = measurements(create_linear_cluster(n, parallel=True))
        raw = AerSimulator(method="stabilizer").run(pair, shots=512, seed_simulator=123).result()
        assert evaluate(*raw.get_counts(), n, half_credit=True).score == 1


@pytest.mark.parametrize("tip", ["QB8", "QB15"])
def test_manual_extension(tmp_path, tip):
    p, extended = extend_cluster21(str(CAL), [21, 22], tip)
    assert extended == layouts()[1]+[tip] == p+[tip]
    with pytest.raises(ValueError):
        extend_cluster21("different", [22], tip)
    circuits, plan = prepare(IQMFakeAphrodite(), extended, parallel=True)
    assert all(s["depth"] == 5 and not s["swap_operations"] for s in plan["settings"])
    plan.update(extend_21=tip, target="emerald", live_calibration=str(CAL), shots=4096,
                circuits=[c.name for c in circuits])
    backend = Mock()
    job = backend.run.return_value
    job.job_id.return_value = "mock"
    result = job.result.return_value
    result.results = [SimpleNamespace(header={"name": c.name}, calibration_set_id=CAL)
                      for c in circuits]
    result.get_counts.return_value = [{"0"*22: 4096}]*2
    submit_one(backend, circuits, plan, tmp_path/"ok", execute=True)
    assert read(tmp_path/"ok/half_credit.json")["22"]["score"] == 1
    result.results.reverse()
    with pytest.raises(ValueError, match="order"):
        submit_one(backend, circuits, plan, tmp_path/"wrong", execute=True)


def test_cut_couplings():
    # Independently solve the required coupling as a transport feasibility problem.
    # Pad the shorter color with a dummy bit so each distribution has equal size.
    from scipy.sparse.csgraph import maximum_bipartite_matching
    from scipy.sparse import csr_matrix
    for n in range(2, 11):
        m = (n+1)//2
        strings = (np.arange(2**m)[:, None] >> np.arange(m)) & 1
        for cut in range(1, 1 << (n-1)):
            cross = np.zeros((m, m), dtype=int)
            for v in range(n-1):
                if ((cut >> v) ^ (cut >> (v+1))) & 1:
                    cross[(v+1)//2, v//2] = 1
            i, j = np.argwhere(cross)[0]
            a, b = cross[:, j], cross[i]
            assert packing(2*np.flatnonzero(a)) == 1
            assert packing(2*np.flatnonzero(b)+1) == 1
            x, y = strings[strings @ a % 2 == 1], strings[strings @ b % 2 == 1]
            compatible = csr_matrix((x @ cross @ y.T) % 2)
            assert np.all(maximum_bipartite_matching(compatible) >= 0)


def test_preflight_and_series(tmp_path):
    pair, plan = frozen()
    path = layouts()[1]
    mapping = {pair[0].find_bit(op.qubits[0]).index: path[pair[0].find_bit(op.clbits[0]).index]
               for op in pair[0].data if op.operation.name == "measure"}
    backend = IQMFakeAphrodite()
    backend.name = "emerald"
    backend.client = Mock()
    backend.client.get_dynamic_quantum_architecture.return_value.calibration_set_id = CAL
    native = [IQMBackend.serialize_circuit(backend, c, mapping) for c in pair]
    definition = CircuitJobDefinition(circuits=native, calibration_set_id=CAL, shots=4096)
    backend.create_circuit_job_definition = Mock(return_value=definition)
    validate(definition)
    with pytest.raises(ValueError):
        validate(CircuitJobDefinition(circuits=native[::-1], calibration_set_id=CAL, shots=4096))
    submit = backend.client.submit_circuit_job
    submit.side_effect = [SimpleNamespace(job_id=f"mock{i}") for i in range(10)]

    def job(_, tracker):
        result = SimpleNamespace(job_id=tracker.job_id, success=True,
                                 get_counts=lambda: [{"0"*21: 4096}]*2,
                                 results=[SimpleNamespace(header={"name": c.name},
                                                          calibration_set_id=CAL) for c in pair])
        return SimpleNamespace(result=Mock(return_value=result))

    dest = tmp_path/"series"
    with pytest.raises(RuntimeError):
        execute(backend, dest)
    submit.assert_not_called()
    from shutil import copytree
    from src.cluster_scale_series import REPLACEMENT

    copytree(REPLACEMENT/"run_01", dest/"run_01")
    save(dest/"plan.json", plan)
    save(dest/"submitted_circuits.json", read(PILOT/"submitted_circuits.json")[2:])
    with patch("src.cluster_scale_series.REPLACEMENT", dest), patch(
            "iqm.qiskit_iqm.iqm_job.IQMJob", job):
        with pytest.raises(RuntimeError):
            execute(backend, dest, approved=True)
        assert len(execute(backend, dest, approved=True, resume=True)) == 10
        with pytest.raises(ValueError):
            execute(backend, dest, approved=True, resume=True)
    stats = read(dest/"summary.json")["half_credit"]
    assert stats["mean"] == (9 + 0.5162353515625)/10
    assert stats["individual_passes"] == 9
    assert submit.call_count == 9
    raw = read(dest/"run_02/raw.json")
    for change in (dict(names=raw["names"][::-1]), dict(calibration_ids=[]),
                   dict(counts=[{"0"*21: 4095}]*2), dict(job_id="wrong")):
        with pytest.raises(ValueError):
            analyze(dict(raw, **change), plan, "mock0")
    partial = tmp_path/"interrupted"
    (partial/"run_01").mkdir(parents=True)
    save(partial/"plan.json", plan)
    save(partial/"submitted_circuits.json", read(PILOT/"submitted_circuits.json")[2:])
    with pytest.raises(RuntimeError):
        audit(partial, plan)
    save(partial/"run_01/job.json", read(PILOT/"job.json"))
    with pytest.raises(ValueError):
        audit(partial, plan)
