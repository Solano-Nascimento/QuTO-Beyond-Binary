"""Sparse modular GHZ fidelity lower bound. No execution or backend access."""
from dataclasses import dataclass
from math import log, pi, sqrt

from qiskit import QuantumCircuit

from src.ghz_witness import _normalise_counts, _validate_state, x_even_parity


@dataclass(frozen=True)
class Setting:
    name: str
    angles: tuple[float, ...]
    sign: int


@dataclass(frozen=True)
class Estimate:
    weights: tuple[int, ...]
    settings: tuple[Setting, ...]
    shots: tuple[int, ...]
    p_z: float
    coherence_filter: float
    residue: float
    score: float
    standard_error: float
    penalty: float
    lower: float


def plan(n, k):
    """Logical q0 first. Angles specify M(theta), not the circuit RZ angle."""
    if any(type(x) is not int for x in (n, k)) or n < 2 or not 1 <= k <= n:
        raise ValueError("Require integer n >= 2 and 1 <= k <= n")
    d = (-n) % k
    weights = (1,) * (n-d) + (2,) * d
    m = sum(weights) // k
    return weights, (Setting("Z", (), 1),) + tuple(
        Setting(f"E{j}", tuple(pi*j*w/k for w in weights), (-1)**(j*m))
        for j in range(k)
    )


def circuits(state, k):
    """Fence the common preparation before local rotations and direct readout."""
    _validate_state(state)
    n = state.num_qubits
    weights, settings = plan(n, k)
    result = []
    for setting in settings:
        qc = QuantumCircuit(n, n, name=setting.name)
        qc.compose(state, inplace=True)
        qc.barrier()
        for i, theta in enumerate(setting.angles):
            if theta:
                qc.rz(-theta, i)
            qc.h(i)
        qc.measure(range(n), range(n))
        qc.metadata = dict(weights=weights, k=k, basis=setting.name,
                           angles=setting.angles, sign=setting.sign)
        result.append(qc)
    return result


def is_residue(bits, weights, k):
    """Input bits in logical order. Exclude both GHZ endpoints."""
    return ("0" in bits and "1" in bits
            and sum(w for w, bit in zip(weights, bits) if bit == "1") % k == 0)


def estimate(counts, n, k, alpha=0.05, logical_to_classical=None):
    """Counts ordered Z, E0, ..., E(k-1). Mapping lists classical indices by logical qubit.

    Plug-in SE and one-sided Hoeffding limit assume independent samples
    of a common state and trusted measurements. No clipping or postselection.
    """
    weights, settings = plan(n, k)
    mapping = tuple(range(n) if logical_to_classical is None else logical_to_classical)
    if any(type(i) is not int for i in mapping) or sorted(mapping) != list(range(n)):
        raise ValueError("Expected a permutation of classical bit indices")
    if len(counts) != k+1 or not 0 < alpha < 1:
        raise ValueError("Expected k+1 histograms and 0 < alpha < 1")
    z, nz = _normalise_counts(counts[0], n)
    p = (z.get("0"*n, 0) + z.get("1"*n, 0)) / nz
    d = sum(v for key, v in z.items()
            if is_residue("".join(key[-1-i] for i in mapping), weights, k)) / nz
    variance = (p+d-(p-d)**2)/(4*nz)
    ranges = (0.25 if k == n else 1.) / nz
    shots = [nz]
    coherence = 0.
    for setting, histogram in zip(settings[1:], counts[1:]):
        even, size = x_even_parity(histogram, n)
        shots.append(size)
        coherence += setting.sign * (2*even-1) / k
        variance += even*(1-even)/(k*k*size)
        ranges += 1/(k*k*size)
    score = (p+coherence-d)/2
    penalty = sqrt(log(1/alpha)*ranges/2)
    return Estimate(weights, settings, tuple(shots), p, coherence, d, score,
                    sqrt(max(0., variance)), penalty, score-penalty)
