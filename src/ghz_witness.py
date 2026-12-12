"""Two setting GHZ fidelity witness; independent of any quantum backend."""

from __future__ import annotations

from dataclasses import dataclass
from math import log, sqrt
from typing import Mapping

from qiskit import QuantumCircuit

GME_THRESHOLD = 0.5


@dataclass(frozen=True)
class WitnessEstimate:
    """Raw two setting witness estimate from separate shot samples."""

    p_z: float
    p_x: float
    fidelity_lower_bound: float
    shots_z: int
    shots_x: int
    standard_error: float


def _validate_state(state: QuantumCircuit) -> None:
    if not isinstance(state, QuantumCircuit) or state.num_qubits < 2:
        raise ValueError("state must be a QuantumCircuit with at least 2 qubits")
    if state.num_clbits or any(instruction.operation.name == "measure" for instruction in state.data):
        raise ValueError("state preparation must contain no classical bits or measurements")


def z_measurement_circuit(state: QuantumCircuit) -> QuantumCircuit:
    """Measure every qubit of a prepared state in the Z basis."""
    _validate_state(state)
    n_qubits = state.num_qubits
    circuit = QuantumCircuit(n_qubits, n_qubits, name="GHZ_Z")
    circuit.compose(state, qubits=range(n_qubits), inplace=True)
    circuit.measure(range(n_qubits), range(n_qubits))
    return circuit


def x_measurement_circuit(state: QuantumCircuit) -> QuantumCircuit:
    """Measure every qubit of a prepared state in the X basis."""
    _validate_state(state)
    n_qubits = state.num_qubits
    circuit = QuantumCircuit(n_qubits, n_qubits, name="GHZ_X")
    circuit.compose(state, qubits=range(n_qubits), inplace=True)
    circuit.h(range(n_qubits))
    circuit.measure(range(n_qubits), range(n_qubits))
    return circuit


def _normalise_counts(counts: Mapping[str, int], n_qubits: int) -> tuple[dict[str, int], int]:
    if n_qubits < 2:
        raise ValueError("n_qubits must be at least 2")
    normalised: dict[str, int] = {}
    for raw_outcome, count in counts.items():
        outcome = "".join(str(raw_outcome).split())
        if len(outcome) != n_qubits or set(outcome) - {"0", "1"}:
            raise ValueError(f"invalid {n_qubits}-bit outcome: {raw_outcome!r}")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError("counts must be nonnegative integers")
        normalised[outcome] = normalised.get(outcome, 0) + count
    shots = sum(normalised.values())
    if shots == 0:
        raise ValueError("at least one shot is required")
    return normalised, shots


def z_population(counts: Mapping[str, int], n_qubits: int) -> tuple[float, int]:
    """Return P_Z and total returned shots, counting every outcome."""
    normalised, shots = _normalise_counts(counts, n_qubits)
    successes = normalised.get("0" * n_qubits, 0) + normalised.get("1" * n_qubits, 0)
    return successes / shots, shots


def x_even_parity(counts: Mapping[str, int], n_qubits: int) -> tuple[float, int]:
    """Return P_X and total returned shots, counting every outcome."""
    normalised, shots = _normalise_counts(counts, n_qubits)
    successes = sum(count for outcome, count in normalised.items() if outcome.count("1") % 2 == 0)
    return successes / shots, shots


def estimate_witness(
    z_counts: Mapping[str, int], x_counts: Mapping[str, int], n_qubits: int
) -> WitnessEstimate:
    """Estimate F_lower = P_Z + P_X - 1 from raw independent counts.

    The standard error is a descriptive binomial plug-in estimate. It is not
    a confidence bound and is zero for some finite samples at the boundary.
    """
    p_z, shots_z = z_population(z_counts, n_qubits)
    p_x, shots_x = x_even_parity(x_counts, n_qubits)
    standard_error = sqrt(p_z * (1 - p_z) / shots_z + p_x * (1 - p_x) / shots_x)
    return WitnessEstimate(p_z, p_x, p_z + p_x - 1, shots_z, shots_x, standard_error)


def hoeffding_fidelity_lower_bound(estimate: WitnessEstimate, alpha: float = 0.05) -> float:
    """Conservative one sided lower bound under independent shot sampling.

    A union bound allocates alpha/2 to each setting. With probability at
    least 1-alpha, the true GHZ fidelity is at least this value, assuming
    trusted measurements and independent shots of a stable state.
    """
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    z_penalty = sqrt(log(2 / alpha) / (2 * estimate.shots_z))
    x_penalty = sqrt(log(2 / alpha) / (2 * estimate.shots_x))
    return estimate.fidelity_lower_bound - z_penalty - x_penalty
