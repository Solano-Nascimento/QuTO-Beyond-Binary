"""Offline preparation and witness plan for orthogonal GHZ targets."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from src.ghz_witness import estimate_witness, z_measurement_circuit, x_measurement_circuit


@dataclass(frozen=True)
class OrthogonalTarget:
    name: str
    flip: bool
    minus: bool


TARGETS = (
    OrthogonalTarget("plus", False, False),
    OrthogonalTarget("minus", False, True),
    OrthogonalTarget("flipped_plus", True, False),
    OrthogonalTarget("flipped_minus", True, True),
)


def ghz_variant(n: int, flip: bool = False, minus: bool = False) -> QuantumCircuit:
    if type(n) is not int or n < 2:
        raise ValueError("n must be at least 2")
    circuit = QuantumCircuit(n, name="GHZ_variant")
    circuit.h(0)
    for target in range(1, n):
        circuit.cx(0, target)
    if minus:
        circuit.z(0)
    if flip:
        circuit.x(0)
    return circuit


def target_states(n: int) -> tuple[np.ndarray, tuple[OrthogonalTarget, ...]]:
    states = []
    for target in TARGETS:
        state = Statevector.from_instruction(ghz_variant(n, target.flip, target.minus)).data
        states.append(state)
    gram = np.asarray(states).conj() @ np.asarray(states).T
    if not np.allclose(gram, np.eye(4)):
        raise ValueError("Target variants are not mutually orthogonal")
    return gram, TARGETS


def witness_settings(n: int, target: OrthogonalTarget) -> tuple[QuantumCircuit, QuantumCircuit]:
    state = ghz_variant(n, target.flip, target.minus)
    z = z_measurement_circuit(state)
    x = x_measurement_circuit(state)
    z.metadata = {"target": target.name, "axis": "Z", "flip": target.flip, "minus": target.minus}
    x.metadata = {"target": target.name, "axis": "X", "flip": target.flip, "minus": target.minus}
    return z, x


def adapt_counts(z_counts: dict[str, int],
                 x_counts: dict[str, int],
                 n: int,
                 target: OrthogonalTarget):
    if target.flip:
        z_counts = {format(int(key, 2) ^ 1, f"0{n}b"): value for key, value in z_counts.items()}
    if target.minus:
        x_counts = {
            format(int(key, 2) ^ int("1" * n, 2), f"0{n}b"): value
            for key, value in x_counts.items()
        }
    return estimate_witness(z_counts, x_counts, n)


def batched_plan(n: int = 10, runs: int = 10, shots_per_setting: int = 1024) -> dict:
    if type(n) is not int or n < 2 or type(runs) is not int or runs < 1:
        raise ValueError("Invalid target plan")
    return {
        "backend": "garnet",
        "targets": [target.name for target in TARGETS],
        "n": n,
        "runs": runs,
        "shots_per_setting": shots_per_setting,
        "circuits_per_job": 8,
        "total_shots": runs * 8 * shots_per_setting,
        "jobs": runs,
        "primary": "mutually orthogonal GHZ targets",
        "multiple_testing": "five-percent family-wise budget proposed",
        "submission": "disabled",
    }
