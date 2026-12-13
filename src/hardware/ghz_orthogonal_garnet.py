"""Offline/preflight-only Garnet plan for four orthogonal GHZ targets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qiskit import transpile
from qiskit import QuantumCircuit

from src.ghz_orthogonal import TARGETS
from src.ghz_witness import z_measurement_circuit, x_measurement_circuit
from src.hardware.preflight import load_edge_benchmark, mock_garnet

ROOT = Path(__file__).resolve().parents[2]


def build_settings(n: int = 10):
    edge_score = load_edge_benchmark()
    backend = mock_garnet(edge_score)

    layout = (9, 4, 8, 5, 1, 3, 13, 10, 6, 2)[:n]
    layout = tuple(q - 1 for q in layout)
    if n > len(layout):
        raise ValueError("The frozen orthogonal layout is limited to 10 qubits")

    circuits = []
    for target in TARGETS:
        state = QuantumCircuit(n, name=f"GHZ_{target.name}")
        state.h(0)

        parent = list(range(n))
        def find(q):
            while parent[q] != q:
                parent[q] = parent[parent[q]]
                q = parent[q]
            return q
        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra
                return True
            return False

        logical_edges = []
        candidates = []
        for i in range(n):
            for j in range(i + 1, n):
                pair = (min(layout[i], layout[j]), max(layout[i], layout[j]))
                if pair in edge_score:
                    candidates.append((edge_score[pair], i, j))
        for agreement, i, j in sorted(candidates, reverse=True):
            if union(i, j):
                logical_edges.append((i, j))
            if len(logical_edges) == n - 1:
                break
        if len(logical_edges) != n - 1:
            raise ValueError("Frozen layout does not contain a spanning tree")
        for control, target_qubit in logical_edges:
            state.cx(control, target_qubit)
        if target.minus:
            state.z(0)
        if target.flip:
            state.x(0)
        z = z_measurement_circuit(state)
        x = x_measurement_circuit(state)
        for setting in (z, x):
            setting.metadata = dict(setting.metadata)
            circuits.append(setting)

    transpiled = transpile(
        circuits,
        backend=backend,
        initial_layout=list(layout),
        optimization_level=1,
        num_processes=1,
        seed_transpiler=42,
        routing_method="none",
    )

    prep_hashes = set()
    for circuit in transpiled:
        prefix = []
        for inst in circuit.data:
            if inst.operation.name == "barrier":
                break
            prefix.append((
                inst.operation.name,
                [circuit.find_bit(q).index for q in inst.qubits],
            ))
        prep_hashes.add(json.dumps(prefix, sort_keys=True))

    return {
        "backend": "garnet",
        "n": n,
        "targets": [target.name for target in TARGETS],
        "layout": list(layout),
        "circuits": len(transpiled),
        "shots_per_setting": 1024,
        "jobs": 10,
        "total_shots": 10 * 8 * 1024,
        "prep_hashes": len(prep_hashes),
        "same_preparation_prefix": len(prep_hashes) == 1,
        "routing_cz": [c.count_ops().get("cz", 0) - (n - 1) for c in transpiled],
        "submission": "disabled",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=10)
    args = parser.parse_args()
    print(json.dumps(build_settings(args.n), indent=2))


if __name__ == "__main__":
    main()
