"""Two-color linear cluster witness. No backend access."""
from dataclasses import dataclass
from math import log, sqrt

from src.cluster_witness import pauli_measurement_circuit
from src.ghz_witness import _normalise_counts, _validate_state


def measurements(state):
    """Return even-X and odd-X circuits, with a common preparation fence."""
    _validate_state(state)
    prep = state.copy()
    prep.barrier()
    circuits = []
    for color in (0, 1):
        basis = "".join("X" if i % 2 == color else "Z" for i in range(state.num_qubits))
        circuit = pauli_measurement_circuit(prep, tuple(basis))
        circuit.name = f"cluster_{basis}"
        circuits.append(circuit)
    return circuits


@dataclass(frozen=True)
class ClusterBound:
    probabilities: tuple[float, float]
    shots: tuple[int, int]
    score: float
    lower95: float


def estimate(even_counts, odd_counts, n):
    """Check all same-color generators jointly for each shot, q0 rightmost."""
    if type(n) is not int or n < 2:
        raise ValueError("Expected at least two qubits")
    probabilities, shots = [], []
    for color, counts in enumerate((even_counts, odd_counts)):
        normalized, size = _normalise_counts(counts, n)
        passed = 0
        for outcome, count in normalized.items():
            bits = [0, *map(int, reversed(outcome)), 0]
            if all(sum(bits[i:i+3]) % 2 == 0 for i in range(color, n, 2)):
                passed += count
        probabilities.append(passed/size)
        shots.append(size)
    score = sum(probabilities)-1
    penalty = sqrt(log(20)/2 * sum(1/s for s in shots))
    return ClusterBound(tuple(probabilities), tuple(shots), score, score-penalty)
