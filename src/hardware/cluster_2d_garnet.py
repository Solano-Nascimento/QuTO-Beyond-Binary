"""Offline/preflight-only 2D Garnet cluster layout."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qiskit import transpile

from src.cluster_2d_study import candidate_layouts
from src.graph_state import graph_state_measurements, grid_edges
from src.hardware.preflight import load_edge_benchmark, mock_garnet


def build_settings(rows: int = 3, columns: int = 3) -> dict:
    candidates = candidate_layouts(rows, columns, limit=1)
    if not candidates:
        raise ValueError("No complete 2D layout found")
    candidate = candidates[0]
    n = rows * columns
    edges = list(grid_edges(rows, columns))
    physical_layout = tuple(candidate.layout)

    backend = mock_garnet(load_edge_benchmark())
    pair = list(graph_state_measurements(n, edges))
    transpiled = transpile(
        pair,
        backend=backend,
        initial_layout=list(physical_layout),
        optimization_level=1,
        num_processes=1,
        seed_transpiler=42,
        routing_method="none",
    )

    expected_cz = len(edges)
    for circuit in transpiled:
        cz = circuit.count_ops().get("cz", 0)
        if cz != expected_cz:
            raise ValueError("Unexpected CZ count or routing")

    return {
        "backend": "garnet",
        "shape": f"{rows}x{columns}",
        "n": n,
        "physical_layout": list(physical_layout),
        "logical_edges": [list(edge) for edge in edges],
        "native_cz": expected_cz,
        "routing_cz": 0,
        "circuits": 2,
        "shots_per_circuit": 4096,
        "total_shots": 8192,
        "mean_edge_agreement": candidate.edge_agreement_mean,
        "min_edge_agreement": candidate.edge_agreement_min,
        "submission": "disabled",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=3)
    parser.add_argument("--columns", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(build_settings(args.rows, args.columns), indent=2))


if __name__ == "__main__":
    main()
