"""Offline/preflight-only Garnet plan for four orthogonal GHZ targets."""

from __future__ import annotations

import argparse
import hashlib
import numpy as np
from qiskit.quantum_info import Statevector
import json
from pathlib import Path

from qiskit import transpile
from qiskit import QuantumCircuit

from src.ghz_orthogonal import TARGETS, adapt_counts, ghz_variant, target_states
from src.hardware.preflight import ghz_from_tree
from src.hardware.preflight import load_edge_benchmark, mock_garnet

ROOT = Path(__file__).resolve().parents[2]


def compile_settings(n=10, backend=None):
    edge_score = load_edge_benchmark(ROOT/"results/raw/edge_benchmark_garnet/counts.json")
    if backend is None:
        backend = mock_garnet(edge_score)

    layout = (9, 4, 8, 5, 1, 3, 13, 10, 6, 2)[:n]
    layout = tuple(q - 1 for q in layout)
    if n > len(layout):
        raise ValueError("The frozen orthogonal layout is limited to 10 qubits")

    if n not in (5,10):
        raise ValueError("Only frozen register sizes")
    circuits = []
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
    tree = ghz_from_tree(list(range(n)), logical_edges)
    root = tree.find_bit(tree.data[0].qubits[0]).index
    for target in TARGETS:
        # Prepare +/- on the root. On a fresh child, Ry(pi/2) Z Ry(-pi/2) = X.
        state = QuantumCircuit(n, n)
        state.ry((-1 if target.minus else 1)*np.pi/2, root)
        for op in tree.data[1:]:
            a,b = [tree.find_bit(q).index for q in op.qubits]
            state.ry(-np.pi/2,b)
            state.cz(a,b)
            state.ry(np.pi/2,b)
        if target.flip:
            state.x(0)
        state.barrier()
        for axis in "ZX":
            setting = state.copy(name=f"GHZ{n}_{target.name}_{axis}")
            if axis == "X":
                setting.ry(-np.pi/2, range(n))
            setting.measure(range(n),range(n))
            circuits.append(setting)

    transpiled = transpile(
        circuits,
        backend=backend,
        initial_layout=list(layout),
        optimization_level=0,
        num_processes=1,
        seed_transpiler=42,
        routing_method="none",
    )

    hashes, vectors = [], []
    for i, target in enumerate(TARGETS):
        hist = []
        for circuit in transpiled[2*i:2*i+2]:
            small, prefix, wires = QuantumCircuit(n), [], {}
            before = True
            for op in circuit.data:
                name = op.operation.name
                if name == "barrier":
                    before = False
                    vector = Statevector.from_instruction(small)
                    if not vector.equiv(Statevector.from_instruction(ghz_variant(n,target.flip,target.minus))):
                        raise ValueError("Wrong native GHZ state")
                    continue
                qs = [circuit.find_bit(q).index for q in op.qubits]
                if name == "measure":
                    wires[circuit.find_bit(op.clbits[0]).index] = qs[0]
                    continue
                if before:
                    prefix.append((name,qs,list(map(float,op.operation.params))))
                small.append(op.operation,[layout.index(q) for q in qs])
            if (before or wires != dict(enumerate(layout)) or circuit.count_ops().get("cz") != n-1
                    or circuit.count_ops().get("swap",0)):
                raise ValueError("Native wiring or routing")
            hashes.append(hashlib.sha256(json.dumps(prefix).encode()).hexdigest())
            hist.append({k:round(p*1024) for k,p in Statevector.from_instruction(small).probabilities_dict().items() if p>1e-10})
        if hashes[-1]!=hashes[-2] or adapt_counts(*hist,n,target).fidelity_lower_bound != 1:
            raise ValueError("Preparation or analyser mismatch")
        vectors.append(vector.data)
    gram = np.asarray(vectors).conj() @ np.asarray(vectors).T
    if not np.allclose(gram,target_states(n)[0]):
        raise ValueError("Nonorthogonal preparations")
    return transpiled, {
        "gram": np.round(gram.real,12).tolist(),
        "prefix_sha256": hashes,
        "depths": [c.depth() for c in transpiled],
        "backend": "garnet",
        "n": n,
        "targets": [target.name for target in TARGETS],
        "layout": list(layout),
        "circuits": len(transpiled),
        "shots_per_setting": 1024,
        "jobs": 10,
        "total_shots": 10 * 8 * 1024,
        "prep_hashes": len(set(hashes)),
        "same_preparation_prefix": hashes[::2] == hashes[1::2],
        "routing_cz": [c.count_ops().get("cz", 0) - (n - 1) for c in transpiled],
        "submission": "disabled",
    }


def build_settings(n=10):
    return compile_settings(n)[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=10)
    args = parser.parse_args()
    print(json.dumps(build_settings(args.n), indent=2))


if __name__ == "__main__":
    main()
