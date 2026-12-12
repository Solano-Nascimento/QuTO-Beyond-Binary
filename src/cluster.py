"""Linear graph/cluster-state preparation."""

from __future__ import annotations

from qiskit import QuantumCircuit


def create_linear_cluster(n_qubits: int = 5, *, parallel: bool = False) -> QuantumCircuit:
    """Prepare the n-qubit linear cluster state without measurements.

    The state is |C_n> = CZ_(0,1)...CZ_(n-2,n-1)|+>^n.
    """
    if isinstance(n_qubits, bool) or not isinstance(n_qubits, int) or n_qubits < 2:
        raise ValueError("n_qubits must be an integer of at least 2")
    circuit = QuantumCircuit(n_qubits, name=f"CLUSTER_LINEAR_{n_qubits}")
    circuit.h(range(n_qubits))
    # CZ gates commute. Separate even and odd edges to expose disjoint pairs.
    layers = 2 if parallel else 1
    for offset in range(layers):
        for left in range(offset, n_qubits - 1, layers):
            circuit.cz(left, left + 1)
    return circuit


def linear_cluster_stabilizers(n_qubits: int = 5) -> tuple[tuple[str, ...], ...]:
    """Return the graph-state stabilizer generators in q0,...,q(n-1) order."""
    if isinstance(n_qubits, bool) or not isinstance(n_qubits, int) or n_qubits < 2:
        raise ValueError("n_qubits must be an integer of at least 2")
    generators = []
    for qubit in range(n_qubits):
        row = ["I"] * n_qubits
        row[qubit] = "X"
        if qubit:
            row[qubit - 1] = "Z"
        if qubit + 1 < n_qubits:
            row[qubit + 1] = "Z"
        generators.append(tuple(row))
    return tuple(generators)
