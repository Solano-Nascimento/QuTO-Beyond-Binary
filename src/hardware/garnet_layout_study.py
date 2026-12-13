"""Offline simple-path layout search for Garnet cluster experiments."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

from qiskit import transpile

from src.cluster import create_linear_cluster
from src.cluster_two import measurements
from src.hardware.preflight import load_edge_benchmark, mock_garnet

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/simulated/cluster_diagnostics/garnet_layout_search.csv"


@dataclass(frozen=True)
class LayoutResult:
    n: int
    path: tuple[int, ...]
    edge_agreement_mean: float
    edge_agreement_min: float
    edge_agreement_sum: float
    depth: int
    cz: int
    routing_cz: int
    prep_hashes: int


def beam_paths(edge_agreement: dict[tuple[int, int], float],
               n: int, width: int = 1000) -> list[tuple[int, ...]]:
    if type(n) is not int or n < 2:
        raise ValueError("n must be at least 2")

    neighbors: dict[int, list[int]] = {}
    undirected = set(edge_agreement)
    for a, b in undirected:
        neighbors.setdefault(a, []).append(b)
        neighbors.setdefault(b, []).append(a)

    def objective(path: tuple[int, ...]) -> tuple[float, float, float]:
        agreements = [
            edge_agreement.get((min(a, b), max(a, b)), 0.0)
            for a, b in zip(path, path[1:])
        ]
        if not agreements:
            return (1.0, 1.0, 1.0)
        return (
            min(agreements),
            mean(agreements),
            sum(agreements),
        )

    beam = [(objective((q,)), (q,)) for q in sorted(neighbors)]
    for _ in range(1, n):
        next_beam = []
        for _, path in beam:
            tail = path[-1]
            for candidate in neighbors[tail]:
                if candidate in path:
                    continue
                candidate_path = path + (candidate,)
                next_beam.append((objective(candidate_path), candidate_path))
        next_beam.sort(key=lambda item: item[0], reverse=True)
        beam = next_beam[:width]
        if not beam:
            break
    return [path for _, path in beam]


def compile_layout(path: tuple[int, ...],
                   backend) -> LayoutResult:
    n = len(path)
    pair = measurements(create_linear_cluster(n, parallel=True))
    tqcs = transpile(
        pair,
        backend=backend,
        initial_layout=list(path),
        optimization_level=1,
        seed_transpiler=42,
        num_processes=1,
        routing_method="none",
    )

    agreement = load_edge_benchmark()
    agreements = [
        agreement.get((min(a, b), max(a, b)), 0.0)
        for a, b in zip(path, path[1:])
    ]
    cz_counts = []
    depths = []
    prep_prefixes = set()
    for tqc in tqcs:
        cz = tqc.count_ops().get("cz", 0)
        cz_counts.append(cz)
        depths.append(tqc.depth())

        prefix = []
        for inst in tqc.data:
            if inst.operation.name == "barrier":
                break
            prefix.append((
                inst.operation.name,
                tqc.find_bit(inst.qubits[0]).index,
            ))
        prep_prefixes.add(json.dumps(prefix, sort_keys=True))

        wires = {
            tqc.find_bit(inst.clbits[0]).index: tqc.find_bit(inst.qubits[0]).index
            for inst in tqc.data if inst.operation.name == "measure"
        }
        if wires != dict(enumerate(path)):
            raise ValueError("Logical-to-classical wiring mismatch")
        if cz != n - 1 or tqc.layout is None:
            raise ValueError("Unexpected CZ count or missing layout")

    return LayoutResult(
        n=n,
        path=path,
        edge_agreement_mean=mean(agreements),
        edge_agreement_min=min(agreements),
        edge_agreement_sum=sum(agreements),
        depth=max(depths),
        cz=max(cz_counts),
        routing_cz=max(cz_counts) - (n - 1),
        prep_hashes=len(prep_prefixes),
    )


def rank_layouts(ns: tuple[int, ...] = (14, 15, 16, 17),
                 width: int = 1000) -> list[LayoutResult]:
    agreement = load_edge_benchmark()
    backend = mock_garnet(agreement)
    results = []
    for n in ns:
        candidates = beam_paths(agreement, n, width)
        for path in candidates:
            results.append(compile_layout(path, backend))
    results.sort(
        key=lambda row: (
            row.edge_agreement_min,
            row.edge_agreement_mean,
            row.edge_agreement_sum,
        ),
        reverse=True,
    )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[14, 15, 16, 17])
    parser.add_argument("--width", type=int, default=1000)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parser_args() if hasattr(parser, "parser_args") else parser.parse_args()

    if args.width < 1:
        raise SystemExit("Width must be positive")
    results = rank_layouts(tuple(args.sizes), args.width)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=LayoutResult.__dataclass_fields__)
        writer.writeheader()
        writer.writerows({**asdict(row), "path": " ".join(map(str, row.path))}
                         for row in results)

    by_size = {}
    for row in results:
        by_size.setdefault(row.n, []).append(row)
    for n in sorted(by_size):
        top = by_size[n][:5]
        print(f"Top {n}-site paths")
        for row in top:
            print(
                f"  {' '.join(map(str, row.path))} "
                f"mean={row.edge_agreement_mean:.6f} "
                f"min={row.edge_agreement_min:.6f} "
                f"sum={row.edge_agreement_sum:.6f}"
            )
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
