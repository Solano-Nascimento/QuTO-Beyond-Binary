"""Backend independent GHZ state preparation on three logical graphs."""

from __future__ import annotations

from typing import Literal

from qiskit import QuantumCircuit

GHZTopology = Literal["star", "chain", "tree"]


def ghz_entangling_edges(n_qubits: int, topology: GHZTopology = "star") -> tuple[tuple[int, int], ...]:
    """Return the ordered CX edges of a GHZ preparation circuit.

    The tree is a balanced binary fanout: target ``i`` is controlled by
    ``(i-1)//2``. It has maximum undirected degree three, which may be easier
    to route than a high-degree star on larger devices.
    """
    if isinstance(n_qubits, bool) or not isinstance(n_qubits, int) or n_qubits < 2:
        raise ValueError("n_qubits must be an integer of at least 2")
    if topology == "star":
        return tuple((0, target) for target in range(1, n_qubits))
    if topology == "chain":
        return tuple((target - 1, target) for target in range(1, n_qubits))
    if topology == "tree":
        return tuple(((target - 1) // 2, target) for target in range(1, n_qubits))
    raise ValueError("topology must be 'star', 'chain', or 'tree'")


def create_ghz(n_qubits: int, topology: GHZTopology = "star") -> QuantumCircuit:
    """Prepare |GHZ_n> on logical qubits 0 through n-1 without measuring.

    The default star circuit preserves the original ``create_ghz(n_qubits)``
    behavior. No variant contains measurement operations. Circuit graphs are
    logical constructions; a backend must route them to physical couplings.
    """
    edges = ghz_entangling_edges(n_qubits, topology)
    name = f"GHZ_{n_qubits}" if topology == "star" else f"GHZ_{n_qubits}_{topology}"
    circuit = QuantumCircuit(n_qubits, name=name)
    circuit.h(0)
    for control, target in edges:
        circuit.cx(control, target)
    return circuit
