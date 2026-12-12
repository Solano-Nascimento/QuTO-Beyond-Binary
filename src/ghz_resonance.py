"""GHZ-only offline preflight for an IQM Resonance-style backend.

The caller supplies an IQM backend or local IQM fake backend. This module
never connects, authenticates, or runs a quantum job. It makes no assumptions
about the target processor's qubit count or topology.
"""

from __future__ import annotations

from typing import Any, Sequence

from src.ghz import GHZTopology
from src.ghz_lagrange import backend_topology, circuit_metrics, transpile_ghz_measurements


def profile_ghz_on_iqm_backend(
    backend: Any,
    n_qubits: int,
    *,
    topologies: Sequence[GHZTopology] = ("star", "chain", "tree"),
    physical_qubits: Sequence[int | str] | None = None,
    optimization_level: int = 1,
    seed_transpiler: int = 2026,
) -> dict[str, Any]:
    """Compare GHZ Z/X circuit routing using only local backend metadata.

    On actual Resonance hardware, the current backend calibration and
    connectivity must be inspected again before selecting a physical layout.
    Default placement is used unless the caller supplies ``physical_qubits``.
    """
    if isinstance(n_qubits, bool) or not isinstance(n_qubits, int) or n_qubits < 2:
        raise ValueError("n_qubits must be an integer of at least 2")
    if n_qubits > backend.num_qubits:
        raise ValueError("backend has fewer physical qubits than the GHZ circuit")
    if not topologies:
        raise ValueError("at least one GHZ topology is required")

    profiles: dict[str, Any] = {}
    for topology in topologies:
        circuits = transpile_ghz_measurements(
            backend, n_qubits, physical_qubits,
            topology=topology, optimization_level=optimization_level,
            seed_transpiler=seed_transpiler,
        )
        profiles[topology] = {
            basis: circuit_metrics(circuit, backend, n_qubits)
            for basis, circuit in circuits.items()
        }
    return {
        "data_origin": "offline_backend_metadata_only",
        "qpu_jobs_submitted": 0,
        "backend_topology": backend_topology(backend),
        "n_qubits": n_qubits,
        "optimization_level": optimization_level,
        "profiles": profiles,
    }
