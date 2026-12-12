"""Connect Bekzhan's selected GHZ tree to our two-setting GHZ witness.

The caller supplies his ``best_group`` and ``ghz_tree`` functions. This
module neither selects hardware nor submits a QPU job.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Callable

from qiskit import QuantumCircuit, transpile

from src.ghz_lagrange import circuit_metrics
from src.ghz_witness import x_measurement_circuit, z_measurement_circuit


def native_circuit_fingerprint(circuit: QuantumCircuit, backend: Any, n_qubits: int) -> str:
    """Hash native instructions and layout; canonicalize symmetric CZ operands."""
    payload = {
        "num_qubits": circuit.num_qubits,
        "num_clbits": circuit.num_clbits,
        "global_phase": repr(float(circuit.global_phase)),
        "physical_mapping": circuit_metrics(circuit, backend, n_qubits)["physical_mapping"],
        "instructions": [
            {
                "name": item.operation.name,
                "params": [repr(float(value)) for value in item.operation.params],
                "qubits": (sorted(circuit.find_bit(qubit).index for qubit in item.qubits)
                           if item.operation.name == "cz" else
                           [circuit.find_bit(qubit).index for qubit in item.qubits]),
                "clbits": [circuit.find_bit(clbit).index for clbit in item.clbits],
            }
            for item in circuit.data
        ],
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def prepare_bekzhan_witness(
    backend: Any,
    n_qubits: int,
    best_group: Callable[[int], tuple[list[int], list[tuple[int, int]]]],
    ghz_tree: Callable[
        [list[int], list[tuple[int, int]]], tuple[QuantumCircuit, int, int]
    ],
    *,
    optimization_level: int = 3,
    seed_transpiler: int = 2026,
) -> dict[str, Any]:
    """Prepare Z/X circuits from the exact selected group and tree.

    Physical indices are those of ``backend``. Native CZ counts and physical
    links are checked after transpilation; a routed circuit is rejected.
    """
    group, tree = best_group(n_qubits)
    if len(group) != n_qubits or len(set(group)) != n_qubits or len(tree) != n_qubits - 1:
        raise ValueError("best_group did not return a spanning tree of the requested size")
    if any(not isinstance(index, int) or not 0 <= index < backend.num_qubits for index in group):
        raise ValueError("best_group returned an invalid physical qubit")
    expected_edges = {frozenset(edge) for edge in tree}
    backend_edges = {frozenset(edge) for edge in backend.coupling_map.get_edges()}
    if len(expected_edges) != n_qubits - 1 or not expected_edges <= backend_edges:
        raise ValueError("best_group tree contains duplicate or unavailable links")
    measured, root, height = ghz_tree(group, tree)
    if measured.num_qubits != n_qubits:
        raise ValueError("ghz_tree returned the wrong circuit size")
    logical_edges = [
        frozenset(group[measured.find_bit(qubit).index] for qubit in instruction.qubits)
        for instruction in measured.data if instruction.operation.name == "cx"
    ]
    if len(logical_edges) != n_qubits - 1 or set(logical_edges) != expected_edges:
        raise ValueError("ghz_tree circuit differs from the selected physical tree")
    state = measured.remove_final_measurements(inplace=False)
    if state.num_clbits or any(instruction.operation.name == "measure" for instruction in state.data):
        raise ValueError("could not remove ghz_tree measurements")
    circuits = dict(zip(
        ("Z", "X"),
        transpile(
            [z_measurement_circuit(state), x_measurement_circuit(state)],
            backend=backend, initial_layout=group,
            optimization_level=optimization_level, seed_transpiler=seed_transpiler,
        ),
        strict=True,
    ))
    metrics = {basis: circuit_metrics(circuit, backend, n_qubits)
               for basis, circuit in circuits.items()}
    expected_named_edges = {
        frozenset(backend.index_to_qubit_name(index) for index in edge)
        for edge in tree
    }
    mapping = [backend.index_to_qubit_name(index) for index in group]
    for basis, circuit in circuits.items():
        two_qubit = [instruction for instruction in circuit.data if len(instruction.qubits) == 2]
        actual_named_edges = {
            frozenset(backend.index_to_qubit_name(circuit.find_bit(qubit).index)
                      for qubit in instruction.qubits)
            for instruction in two_qubit
        }
        if (len(two_qubit) != n_qubits - 1 or
                any(instruction.operation.name != "cz" for instruction in two_qubit) or
                actual_named_edges != expected_named_edges or
                metrics[basis]["swap_operations"] != 0 or
                [item["initial"] for item in metrics[basis]["physical_mapping"]] != mapping or
                [item["final"] for item in metrics[basis]["physical_mapping"]] != mapping):
            raise ValueError(f"{basis} transpilation introduced routing overhead")
    return {
        "circuits": circuits,
        "metrics": metrics,
        "selection": {
            "group_indices": list(group),
            "physical_mapping": mapping,
            "tree_edges_indices": [list(edge) for edge in tree],
            "tree_edges_physical": [
                [backend.index_to_qubit_name(index) for index in edge] for edge in tree
            ],
            "root_index": root,
            "root_physical": backend.index_to_qubit_name(root),
            "height": height,
        },
    }
