"""Local Clifford and Pauli noise studies for GHZ witness circuits.

This module uses Qiskit Aer only. It never connects to IQM services or submits
hardware jobs. The logical CX noise model is illustrative, not a calibration
model for a particular native CZ device.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Any

from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

from src.ghz import GHZTopology, create_ghz, ghz_entangling_edges
from src.ghz_witness import (
    GME_THRESHOLD,
    estimate_witness,
    hoeffding_fidelity_lower_bound,
    x_measurement_circuit,
    z_measurement_circuit,
)


@dataclass(frozen=True)
class GHZNoise:
    """Independent depolarizing gate and bit-flip readout model parameters."""

    single_qubit_depolarizing: float = 0.0
    two_qubit_depolarizing: float = 0.0
    readout_0_to_1: float = 0.0
    readout_1_to_0: float = 0.0

    def __post_init__(self) -> None:
        for field, value in asdict(self).items():
            if not isinstance(value, (int, float)) or not 0 <= value <= 1:
                raise ValueError(f"{field} must be a probability between 0 and 1")


def build_noise_model(noise: GHZNoise) -> NoiseModel:
    """Attach Pauli depolarization to H/CX and classical readout confusion."""
    model = NoiseModel()
    if noise.single_qubit_depolarizing:
        model.add_all_qubit_quantum_error(
            depolarizing_error(noise.single_qubit_depolarizing, 1), "h"
        )
    if noise.two_qubit_depolarizing:
        model.add_all_qubit_quantum_error(
            depolarizing_error(noise.two_qubit_depolarizing, 2), "cx"
        )
    if noise.readout_0_to_1 or noise.readout_1_to_0:
        model.add_all_qubit_readout_error(
            ReadoutError([
                [1 - noise.readout_0_to_1, noise.readout_0_to_1],
                [noise.readout_1_to_0, 1 - noise.readout_1_to_0],
            ])
        )
    return model


def ideal_readout_only_witness(n_qubits: int, readout_flip: float) -> float:
    """Exact F_lower for an ideal GHZ with symmetric independent readout flips.

    P_Z = (1-r)^n + r^n, and P_X = [1 + (1-2r)^n]/2. This formula provides an
    independent check of the sampled readout-only Aer simulation.
    """
    ghz_entangling_edges(n_qubits)
    if not isinstance(readout_flip, (int, float)) or not 0 <= readout_flip <= 1:
        raise ValueError("readout_flip must be a probability between 0 and 1")
    p_z = (1 - readout_flip) ** n_qubits + readout_flip**n_qubits
    p_x = (1 + (1 - 2 * readout_flip) ** n_qubits) / 2
    return p_z + p_x - 1


def simulate_ghz(
    n_qubits: int,
    topology: GHZTopology = "star",
    noise: GHZNoise = GHZNoise(),
    *,
    shots: int = 1024,
    seed: int = 2026,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Run the Z/X GHZ witness locally with the Aer stabilizer simulator.

    Raw counts are returned for both settings. Every observed outcome is used
    by the witness. The one-sided bound applies per simulation point under the
    independent-shot model; it is not a simultaneous sweep-wide guarantee.
    """
    if isinstance(shots, bool) or not isinstance(shots, int) or shots < 1:
        raise ValueError("shots must be a positive integer")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a nonnegative integer")

    state = create_ghz(n_qubits, topology)
    circuits = [z_measurement_circuit(state), x_measurement_circuit(state)]
    model = build_noise_model(noise)
    simulator = AerSimulator(method="stabilizer", noise_model=model, max_parallel_threads=1)
    started = perf_counter()
    result = simulator.run(circuits, shots=shots, seed_simulator=seed).result()
    elapsed = perf_counter() - started
    if not result.success:
        raise RuntimeError("Aer stabilizer simulation failed")
    if any(experiment.metadata.get("method") != "stabilizer" for experiment in result.results):
        raise RuntimeError("Aer did not use the requested stabilizer method")

    z_counts, x_counts = result.get_counts(0), result.get_counts(1)
    estimate = estimate_witness(z_counts, x_counts, n_qubits)
    edges = ghz_entangling_edges(n_qubits, topology)
    max_degree = max(sum(a == index or b == index for a, b in edges)
                     for index in range(n_qubits))
    confidence_lower = hoeffding_fidelity_lower_bound(estimate, alpha)
    return {
        "data_origin": "simulated",
        "simulator_method": "stabilizer",
        "n_qubits": n_qubits,
        "topology": topology,
        "noise": asdict(noise),
        "shots_per_setting_requested": shots,
        "shots_z_returned": estimate.shots_z,
        "shots_x_returned": estimate.shots_x,
        "seed": seed,
        "p_z": estimate.p_z,
        "p_x": estimate.p_x,
        "fidelity_lower_bound": estimate.fidelity_lower_bound,
        "binomial_standard_error": estimate.standard_error,
        "confidence_alpha": alpha,
        "one_sided_confidence_lower_bound": confidence_lower,
        "certified_gme_at_confidence": confidence_lower > GME_THRESHOLD,
        "state_depth": state.depth(),
        "logical_two_qubit_gates": len(edges),
        "maximum_logical_degree": max_degree,
        "simulation_seconds": elapsed,
        "raw_counts": {"Z": dict(z_counts), "X": dict(x_counts)},
    }
