"""Independent state and circuit checks for the modular GHZ witness."""
import numpy as np
import pytest
from iqm.qiskit_iqm import IQMFakeAdonis
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import DensityMatrix, Statevector, random_density_matrix, random_statevector
from qiskit_aer import AerSimulator

from src.ghz import create_ghz
from src.ghz_filter import circuits, estimate, is_residue, plan
from src.ghz_witness import estimate_witness


def probabilities(state, k):
    n = state.num_qubits
    return [state.evolve(c.remove_final_measurements(inplace=False)).probabilities()
            for c in circuits(QuantumCircuit(n), k)]


def exact(state, k):
    n = state.num_qubits
    w, settings = plan(n, k)
    z, *eq = probabilities(state, k)
    d = sum(p for i, p in enumerate(z) if is_residue(format(i, f"0{n}b")[::-1], w, k))
    parity = [(-1)**i.bit_count() for i in range(len(z))]
    c = sum(s.sign * (p @ parity) for s, p in zip(settings[1:], eq)) / k
    return (z[0]+z[-1]+c-d)/2


@pytest.mark.parametrize("n", range(2, 7))
def test_exact(n):
    plus = Statevector(create_ghz(n))
    qc = create_ghz(n)
    qc.z(0)
    minus = Statevector(qc)
    qc = create_ghz(n)
    qc.p(0.73, 0)
    phased = Statevector(qc)
    mixed = DensityMatrix((DensityMatrix(plus).data+DensityMatrix(minus).data)/2)
    product = Statevector.from_label("0"*n)
    split = Statevector.from_label("0").tensor(Statevector(create_ghz(n-1))) if n > 2 else product
    for state in (plus, minus, phased, mixed, product, split,
                  random_statevector(2**n, seed=n), random_density_matrix(2**n, seed=n)):
        direct = (abs(plus.inner(state))**2 if isinstance(state, Statevector)
                  else (plus.data.conj() @ state.data @ plus.data).real)
        for k in range(1, n+1):
            value = exact(state, k)
            assert value <= direct+1e-10
            if k == n:
                assert value == pytest.approx(direct, abs=1e-10)


def test_counterexample():
    plus = DensityMatrix(create_ghz(3))
    other = (Statevector.from_label("001")-Statevector.from_label("110")) / np.sqrt(2)
    rho = DensityMatrix(.6*plus.data+.4*DensityMatrix(other).data)
    assert [exact(rho, k) for k in (1, 2, 3)] == pytest.approx([.2, .6, .6])


def test_order_and_counts():
    w, settings = plan(5, 4)
    assert w == (1, 1, 2, 2, 2) and all(s.sign == 1 for s in settings)
    assert [s.sign for s in plan(5, 5)[1][1:]] == [1,-1,1,-1,1]
    assert [i for i in range(13) if is_residue("1"*i+"0"*(12-i), (1,)*12, 4)] == [4,8]
    z = {"11000": 4, "00011": 1, "11111": 5}
    eq = [{"00000": i} for i in (3, 5, 7)] + [{"00001": 101}]
    e = estimate([z, *eq], 5, 4)
    assert e.residue == .4 and e.coherence_filter == .5 and e.shots == (10,3,5,7,101)
    assert estimate([z, *eq], 5, 4, logical_to_classical=reversed(range(5))).residue == .1
    x = {"00000": 3, "00001": 7}
    base = estimate_witness(z, x, 5)
    b = estimate([z, x], 5, 1)
    assert b.score == pytest.approx(base.fidelity_lower_bound)
    assert b.standard_error == pytest.approx(base.standard_error)
    assert estimate([{"01": 1}, {"01": 1}], 2, 1).score == -1


def test_invalid():
    for args in [(1,1), (2,3), (2,0), (3,True), (2.5,1)]:
        with pytest.raises(ValueError):
            plan(*args)
    for bad in [{}, {"00": -1}, {"0x": 1}, {"000": 1}, {"11": 0}]:
        with pytest.raises(ValueError):
            estimate([{"00": 1}, bad], 2, 1)
    with pytest.raises(ValueError):
        estimate([{"00": 1}]*2, 2, 1, logical_to_classical=[1,1])
    with pytest.raises(ValueError):
        circuits(QuantumCircuit(3, 3), 2)


def test_transpiled_prefix_and_sampling():
    for k in (1,4,5):
        cs = circuits(create_ghz(5), k)
        compiled = transpile(cs, backend=IQMFakeAdonis(), initial_layout=[2,0,1,3,4],
                             seed_transpiler=42, optimization_level=1, num_processes=1)
        prefixes = []
        for c in compiled:
            cut = next(i for i, op in enumerate(c.data) if op.operation.name == "barrier")
            prefixes.append([(op.operation.name, tuple(op.operation.params),
                              tuple(c.find_bit(q).index for q in op.qubits)) for op in c.data[:cut]])
            assert all(len(op.qubits) == 1 for op in c.data[cut+1:])
            assert c.count_ops()["cz"] == 4
        assert all(p == prefixes[0] for p in prefixes)
        print(k, [c.depth() for c in compiled])
        result = AerSimulator().run(cs, shots=512, seed_simulator=42).result()
        assert estimate(result.get_counts(), 5, k).score == pytest.approx(1)
