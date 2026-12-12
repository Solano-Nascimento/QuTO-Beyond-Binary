"""Offline GHZ preflight for IQM Garnet. Submits NO jobs.

Transpiles Bereke's measurement settings `circuits(create_ghz(n), k)` (Z, E0, ..., E(k-1))
for several layouts and checks, for every basis:
  * CZ count, routing CZ (CZ beyond the n-1 logical entanglers), depth
  * identical native preparation prefix through the barrier (prep hash)
  * identical virtual->physical layout across settings
  * final logical -> classical mapping (logical i must be read into classical bit i)

Default backend is an offline mock built from Garnet's measured coupling map
(results/raw/edge_benchmark_garnet/counts.json) with Garnet's native gates (r, cz).
Use --live to transpile against the real Garnet backend object (still no jobs).

Run from the repository root:
    python -m src.hardware.preflight                 # offline mock, writes CSV
    python -m src.hardware.preflight --n 5 10 --k 1 2
"""
import argparse
import csv
import hashlib
import json
import os
from collections import deque

from qiskit import QuantumCircuit, transpile
from qiskit.providers.fake_provider import GenericBackendV2

from src.ghz import create_ghz
from src.ghz_filter import circuits as basis_circuits

EDGE_FILE = "results/raw/edge_benchmark_garnet/counts.json"


# ---------------------------------------------------------------- backend
def load_edge_benchmark(path=EDGE_FILE):
    with open(path) as f:
        d = json.load(f)
    shots = d["shots"]
    score = {}
    for (a, b), c in zip(d["edges"], d["counts"]):
        score[(min(a, b), max(a, b))] = (c.get("00", 0) + c.get("11", 0)) / shots
    return score


def mock_garnet(edge_score):
    n = 1 + max(max(e) for e in edge_score)
    cmap = [[a, b] for a, b in edge_score] + [[b, a] for a, b in edge_score]
    return GenericBackendV2(num_qubits=n, basis_gates=["r", "cz", "id"],
                            coupling_map=cmap, seed=7)


# ---------------------------------------------------------------- layouts
def best_group(edge_score, n):
    """Greedy connected group of n physical qubits along the best couplers."""
    err = {e: 1 - s for e, s in edge_score.items()}
    start = min(err, key=err.get)
    group, tree = set(start), [start]
    while len(group) < n:
        cand = [(e, x) for e, x in err.items() if (e[0] in group) != (e[1] in group)]
        if not cand:
            break
        e, _ = min(cand, key=lambda t: t[1])
        group.update(e)
        tree.append(e)
    return sorted(group), tree


def ghz_from_tree(group, tree):
    """GHZ preparation (no measurement) along `tree`, rooted at its centre.
    Logical qubit i lives on physical qubit group[i]."""
    adj = {q: [] for q in group}
    for a, b in tree:
        adj[a].append(b)
        adj[b].append(a)

    def bfs(root):
        dist, order, parent = {root: 0}, [root], {}
        dq = deque([root])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v], parent[v] = dist[u] + 1, u
                    order.append(v)
                    dq.append(v)
        return max(dist.values()), order, parent

    root = min(group, key=lambda q: bfs(q)[0])
    _, order, parent = bfs(root)
    idx = {q: i for i, q in enumerate(group)}
    qc = QuantumCircuit(len(group), name=f"GHZ_{len(group)}_hwtree")
    qc.h(idx[root])
    for v in order[1:]:
        qc.cx(idx[parent[v]], idx[v])
    return qc


# ---------------------------------------------------------------- checks
def _serialize(circ, stop_at_first_barrier=False):
    parts = []
    for inst in circ.data:
        name = inst.operation.name
        qubits = [circ.find_bit(q).index for q in inst.qubits]
        params = []
        for p in inst.operation.params:
            try:
                params.append(round(float(p), 10))
            except (TypeError, ValueError):
                params.append(str(p))
        parts.append(f"{name}{qubits}{params}")
        if stop_at_first_barrier and name == "barrier":
            break
    return "|".join(parts)


def _hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def check(label, state, k, backend, initial_layout=None, optimization_level=3, seed=7):
    n = state.num_qubits
    logical_2q = sum(1 for i in state.data if i.operation.num_qubits == 2)
    circs = list(basis_circuits(state, k))
    tqcs = transpile(circs, backend, initial_layout=initial_layout,
                     optimization_level=optimization_level, seed_transpiler=seed)
    rows = []
    for c, t in zip(circs, tqcs):
        v2p = list(t.layout.final_index_layout())
        meas = {}
        for inst in t.data:
            if inst.operation.name == "measure":
                meas[t.find_bit(inst.clbits[0]).index] = t.find_bit(inst.qubits[0]).index
        mapping_ok = all(meas.get(i) == v2p[i] for i in range(n))
        cz = int(t.count_ops().get("cz", 0))
        rows.append({
            "config": label, "n": n, "k": k, "basis": c.metadata["basis"],
            "cz": cz, "routing_cz": cz - logical_2q, "depth": t.depth(),
            "physical": v2p, "prep_hash": _hash(_serialize(t, True)),
            "logical_to_classical_ok": mapping_ok,
        })
    same_prep = len({r["prep_hash"] for r in rows}) == 1
    same_layout = len({tuple(r["physical"]) for r in rows}) == 1
    for r in rows:
        r["same_prep_all_bases"] = same_prep
        r["same_layout_all_bases"] = same_layout
    return rows


def compare(backend, edge_score, ns, ks):
    out = []
    for n in ns:
        group, tree = best_group(edge_score, n)
        configs = [
            ("star/default", create_ghz(n, "star"), None),
            ("chain/default", create_ghz(n, "chain"), None),
            ("tree/default", create_ghz(n, "tree"), None),
            ("hw-tree/best-qubits", ghz_from_tree(group, tree), group),
        ]
        for k in ks:
            if not 1 <= k <= n:
                continue
            for label, state, layout in configs:
                out += check(label, state, k, backend, layout)
    return out


def print_summary(rows):
    print(f"{'config':>22} {'n':>3} {'k':>2} {'CZ':>4} {'rCZ':>4} {'depth Z/E':>12} "
          f"{'prep=':>6} {'layout=':>8} {'map ok':>7}")
    seen = {}
    for r in rows:
        seen.setdefault((r["config"], r["n"], r["k"]), []).append(r)
    for (cfg, n, k), rs in seen.items():
        depths = "/".join(str(r["depth"]) for r in rs)
        print(f"{cfg:>22} {n:>3} {k:>2} {rs[0]['cz']:>4} {rs[0]['routing_cz']:>4} "
              f"{depths:>12} {str(rs[0]['same_prep_all_bases']):>6} "
              f"{str(rs[0]['same_layout_all_bases']):>8} "
              f"{str(all(r['logical_to_classical_ok'] for r in rs)):>7}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, nargs="+", default=[5, 10, 15, 20])
    ap.add_argument("--k", type=int, nargs="+", default=[1, 2, 4])
    ap.add_argument("--live", action="store_true",
                    help="transpile against the real Garnet backend object (no jobs)")
    ap.add_argument("--out", default="results/processed/preflight_garnet.csv")
    args = ap.parse_args()

    edge_score = load_edge_benchmark()
    if args.live:
        from src.hardware.connect import get_backend
        backend = get_backend("garnet")
    else:
        backend = mock_garnet(edge_score)

    rows = compare(backend, edge_score, args.n, args.k)
    print_summary(rows)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({**r, "physical": " ".join(map(str, r["physical"]))})
    print(f"\nSaved {len(rows)} rows to {args.out}  (backend: "
          f"{'LIVE object, no jobs' if args.live else 'offline Garnet mock'})")


if __name__ == "__main__":
    main()
