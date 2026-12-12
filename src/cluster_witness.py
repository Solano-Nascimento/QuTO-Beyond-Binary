"""Stabilizer-fidelity witness for linear cluster states."""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from typing import Mapping

from qiskit import QuantumCircuit

from src.cluster import linear_cluster_stabilizers

GME_THRESHOLD = 0.5
_PAULI_PRODUCT = {
    ("I", "I"): (1, "I"), ("I", "X"): (1, "X"), ("I", "Y"): (1, "Y"), ("I", "Z"): (1, "Z"),
    ("X", "I"): (1, "X"), ("Y", "I"): (1, "Y"), ("Z", "I"): (1, "Z"),
    ("X", "X"): (1, "I"), ("Y", "Y"): (1, "I"), ("Z", "Z"): (1, "I"),
    ("X", "Y"): (1j, "Z"), ("Y", "X"): (-1j, "Z"),
    ("Y", "Z"): (1j, "X"), ("Z", "Y"): (-1j, "X"),
    ("Z", "X"): (1j, "Y"), ("X", "Z"): (-1j, "Y"),
}


@dataclass(frozen=True)
class ClusterWitnessEstimate:
    fidelity: float
    standard_error: float
    terms: int
    shots: int


def _multiply(left: tuple[str, ...], right: tuple[str, ...]) -> tuple[complex, tuple[str, ...]]:
    phase = 1 + 0j
    result = []
    for a, b in zip(left, right):
        local_phase, local_pauli = _PAULI_PRODUCT[(a, b)]
        phase *= local_phase
        result.append(local_pauli)
    return phase, tuple(result)


def cluster_stabilizer_terms(n_qubits: int = 5) -> tuple[tuple[int, tuple[str, ...]], ...]:
    """Expand |C><C| = 2^-n sum_g g into signed Pauli terms."""
    generators = linear_cluster_stabilizers(n_qubits)
    identity = ("I",) * n_qubits
    terms = []
    for mask in range(1 << n_qubits):
        phase = 1 + 0j
        term = identity
        for index, generator in enumerate(generators):
            if mask & (1 << index):
                local_phase, term = _multiply(term, generator)
                phase *= local_phase
        if abs(phase.imag) > 1e-9 or round(phase.real) not in (-1, 1):
            raise RuntimeError("unexpected non-Hermitian stabilizer term")
        terms.append((int(round(phase.real)), term))
    return tuple(terms)


def pauli_measurement_circuit(state: QuantumCircuit, term: tuple[str, ...]) -> QuantumCircuit:
    """Append local basis changes and measurements for one q0-first Pauli term."""
    if state.num_clbits or any(item.operation.name == "measure" for item in state.data):
        raise ValueError("state preparation must contain no classical bits or measurements")
    if len(term) != state.num_qubits or any(pauli not in "IXYZ" for pauli in term):
        raise ValueError("term must contain one I/X/Y/Z entry per qubit")
    circuit = QuantumCircuit(state.num_qubits, state.num_qubits, name="CLUSTER_PAULI")
    circuit.compose(state, inplace=True)
    for qubit, pauli in enumerate(term):
        if pauli == "X":
            circuit.h(qubit)
        elif pauli == "Y":
            circuit.sdg(qubit)
            circuit.h(qubit)
    circuit.measure(range(state.num_qubits), range(state.num_qubits))
    return circuit


def pauli_expectation(counts: Mapping[str, int], term: tuple[str, ...]) -> tuple[float, int]:
    """Return the signed parity expectation and returned shot count."""
    shots = sum(counts.values())
    if shots <= 0:
        raise ValueError("at least one shot is required")
    total = 0
    for raw, count in counts.items():
        outcome = "".join(str(raw).split())
        if len(outcome) != len(term) or set(outcome) - {"0", "1"}:
            raise ValueError("invalid measurement outcome")
        active = sum(bit == "1" for bit, pauli in zip(reversed(outcome), term) if pauli != "I")
        total += count * (-1 if active % 2 else 1)
    return total / shots, shots


def estimate_cluster_fidelity(
    counts_by_term: Mapping[tuple[str, ...], Mapping[str, int]],
    n_qubits: int = 5,
) -> ClusterWitnessEstimate:
    """Estimate the cluster fidelity from raw counts for all 2^n terms."""
    terms = cluster_stabilizer_terms(n_qubits)
    expectations = []
    total_shots = 0
    variance = 0.0
    for sign, term in terms:
        if term not in counts_by_term:
            raise ValueError("counts are missing a stabilizer term")
        expectation, shots = pauli_expectation(counts_by_term[term], term)
        value = sign * expectation
        expectations.append(value)
        total_shots += shots
        variance += max(0.0, 1 - expectation * expectation) / shots
    return ClusterWitnessEstimate(
        fidelity=sum(expectations) / len(expectations),
        standard_error=sqrt(variance) / len(expectations),
        terms=len(expectations),
        shots=total_shots,
    )
