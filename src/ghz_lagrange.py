"""IQM backend discovery and topology aware GHZ transpilation.

No function in this module submits a job. The only network operation is the
explicit call to ``connect_lagrange`` to obtain read only backend metadata.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Sequence

from qiskit import QuantumCircuit, transpile

from src.ghz import GHZTopology, create_ghz
from src.ghz_witness import x_measurement_circuit, z_measurement_circuit

LAGRANGE_URL = "https://spark.quantum.linksfoundation.com/"
LAGRANGE_QUBITS = frozenset({"QB1", "QB2", "QB3", "QB4", "QB5"})
LAGRANGE_EDGES = frozenset(
    {frozenset({"QB3", leaf}) for leaf in ("QB1", "QB2", "QB4", "QB5")}
)


def connect_lagrange(tokens_file: str | Path = "tokens.json") -> Any:
    """Obtain the live backend using IQM Client's token file mechanism.

    This queries backend metadata but does not submit a QPU job. The token
    contents are never read or printed by this function.
    """
    path = Path(tokens_file).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"IQM token file missing: {path}")
    os.environ["IQM_TOKENS_FILE"] = str(path)

    from iqm.qiskit_iqm import IQMProvider

    provider = IQMProvider(LAGRANGE_URL, quantum_computer="default")
    return provider.get_backend()


def backend_topology(backend: Any) -> dict[str, Any]:
    """Read qubit names and couplings from the backend's current metadata."""
    names = [backend.index_to_qubit_name(index) for index in range(backend.num_qubits)]
    if len(set(names)) != len(names):
        raise ValueError("backend returned duplicate physical qubit names")
    edges = [
        [names[first], names[second]]
        for first, second in backend.coupling_map.get_edges()
    ]
    return {"backend": backend.name, "index_to_name": names, "couplings": edges}


def lagrange_star_layout(backend: Any, n_qubits: int = 5) -> list[int]:
    """Place logical qubit 0 on QB3 after validating the live topology.

    Remaining logical qubits go on available leaves. This method deliberately
    reads backend indexing instead of assuming that QB3 has index 2.
    """
    if not 2 <= n_qubits <= 5:
        raise ValueError("LAGRANGE supports GHZ circuits with 2 to 5 qubits")
    topology = backend_topology(backend)
    names = topology["index_to_name"]
    edges = {frozenset(edge) for edge in topology["couplings"]}
    if set(names) != LAGRANGE_QUBITS or edges != LAGRANGE_EDGES:
        raise ValueError("backend topology differs from the documented LAGRANGE star")
    indices = {name: index for index, name in enumerate(names)}
    leaves = [name for name in names if name != "QB3"]
    return [indices["QB3"], *(indices[name] for name in leaves[: n_qubits - 1])]


def resolve_layout(
    backend: Any, n_qubits: int, physical_qubits: Sequence[int | str] | None
) -> list[int] | None:
    """Translate a user supplied mapping into backend physical indices."""
    if physical_qubits is None:
        return None
    if len(physical_qubits) != n_qubits:
        raise ValueError("physical_qubits must have one entry per logical qubit")
    names = [backend.index_to_qubit_name(index) for index in range(backend.num_qubits)]
    name_to_index = {name: index for index, name in enumerate(names)}
    layout: list[int] = []
    for physical in physical_qubits:
        if isinstance(physical, bool):
            raise ValueError("physical qubit indices must be integers or IQM names")
        if isinstance(physical, str):
            if physical not in name_to_index:
                raise ValueError(f"unknown physical qubit name: {physical}")
            layout.append(name_to_index[physical])
        elif isinstance(physical, int) and 0 <= physical < backend.num_qubits:
            layout.append(physical)
        else:
            raise ValueError(f"invalid physical qubit index: {physical!r}")
    if len(set(layout)) != len(layout):
        raise ValueError("physical qubits must be distinct")
    return layout


def transpile_ghz_measurements(
    backend: Any,
    n_qubits: int = 5,
    physical_qubits: Sequence[int | str] | None = None,
    *,
    topology: GHZTopology = "star",
    optimization_level: int = 3,
    seed_transpiler: int = 2026,
) -> dict[str, QuantumCircuit]:
    """Transpile both witness settings with the same optional physical layout."""
    state = create_ghz(n_qubits, topology)
    circuits = [z_measurement_circuit(state), x_measurement_circuit(state)]
    layout = resolve_layout(backend, n_qubits, physical_qubits)
    transpiled = transpile(
        circuits,
        backend=backend,
        initial_layout=layout,
        optimization_level=optimization_level,
        seed_transpiler=seed_transpiler,
    )
    return dict(zip(("Z", "X"), transpiled, strict=True))


def circuit_metrics(circuit: QuantumCircuit, backend: Any, n_qubits: int) -> dict[str, Any]:
    """Report routing and gate metrics for a transpiled circuit.

    Gate counts exclude measurements, delays, and barriers. Two qubit counts
    include every two qubit operation, including a SWAP if one remains.
    """
    gates = [
        instruction
        for instruction in circuit.data
        if instruction.operation.name not in {"measure", "delay", "barrier"}
    ]
    layout = circuit.layout
    if layout is None:
        raise ValueError("circuit has no transpiler layout")
    # Qiskit 2.1 can raise IndexError when filtering ancillas for a circuit
    # smaller than a large backend. Original logical qubits occupy the first
    # n_qubits input indices, so retain the full layout before slicing.
    initial = layout.initial_index_layout(filter_ancillas=False)[:n_qubits]
    final = layout.final_index_layout(filter_ancillas=False)[:n_qubits]
    return {
        "depth": circuit.depth(),
        "total_gate_count": len(gates),
        "two_qubit_gate_count": sum(len(instruction.qubits) == 2 for instruction in gates),
        "swap_operations": sum(instruction.operation.name == "swap" for instruction in gates),
        "physical_mapping": [
            {
                "logical": logical,
                "initial": backend.index_to_qubit_name(initial[logical]),
                "final": backend.index_to_qubit_name(final[logical]),
            }
            for logical in range(n_qubits)
        ],
    }


def compare_transpilation(backend: Any, n_qubits: int = 5) -> dict[str, Any]:
    """Compare default Qiskit routing with verified LAGRANGE star placement."""
    star = lagrange_star_layout(backend, n_qubits)
    default = transpile_ghz_measurements(backend, n_qubits)
    optimized = transpile_ghz_measurements(backend, n_qubits, star)
    return {
        "backend_topology": backend_topology(backend),
        "default": {
            basis: circuit_metrics(circuit, backend, n_qubits)
            for basis, circuit in default.items()
        },
        "star_mapping": {
            basis: circuit_metrics(circuit, backend, n_qubits)
            for basis, circuit in optimized.items()
        },
    }
