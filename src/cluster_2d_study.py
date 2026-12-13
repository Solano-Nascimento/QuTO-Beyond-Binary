"""Offline search for 3x3 and 2x5 cluster layouts on Garnet."""

from __future__ import annotations

import argparse
import csv
import itertools
from dataclasses import asdict, dataclass
from pathlib import Path

from src.graph_state import bipartition, grid_edges
from src.hardware.preflight import load_edge_benchmark


@dataclass(frozen=True)
class GridLayout:
    rows: int
    columns: int
    layout: tuple[int, ...]
    edge_agreement_mean: float
    edge_agreement_min: float
    edge_agreement_sum: float


def candidate_layouts(rows: int, columns: int,
                      nodes: tuple[int, ...] | None = None,
                      limit: int = 20) -> list[GridLayout]:
    if type(rows) is not int or type(columns) is not int or rows < 1 or columns < 1:
        raise ValueError("Invalid grid shape")
    edge_score = load_edge_benchmark()
    if nodes is None:
        available_nodes = tuple(sorted({node for edge in edge_score for node in edge}))
    else:
        available_nodes = tuple(sorted(nodes))
    required = rows * columns
    grid_edges0 = grid_edges(rows, columns)
    ranked = []
    for layout in itertools.combinations(available_nodes, required):
        mapped = {}
        valid = True
        for logical, physical in enumerate(layout):
            mapped[logical] = physical
        agreement = []
        for a, b in grid_edges0:
            pa, pb = mapped[a], mapped[b]
            pair = (min(pa, pb), max(pa, pb))
            if pair not in edge_score:
                valid = False
                break
            agreement.append(edge_score[pair])
        if valid:
            ranked.append(GridLayout(
                rows=rows,
                columns=columns,
                layout=layout,
                edge_agreement_mean=sum(agreement) / len(agreement),
                edge_agreement_min=min(agreement),
                edge_agreement_sum=sum(agreement),
            ))
    ranked.sort(
        key=lambda item: (item.edge_agreement_min,
                          item.edge_agreement_mean,
                          item.edge_agreement_sum),
        reverse=True,
    )
    return ranked[:limit]


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--out", type=Path,
                        default=Path("results/simulated/cluster_diagnostics/garnet_2d_layouts.csv"))
    args = parser.parse_args()

    all_rows = []
    for shape in ((3, 3), (2, 5)):
        for layout in candidate_layouts(*shape, limit=args.limit):
            all_rows.append({**asdict(layout), "layout": " ".join(map(str, layout.layout))})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=all_rows[0])
        writer.writeheader()
        writer.writerows(all_rows)

    for row in all_rows:
        print(
            f"{row['rows']}x{row['columns']} "
            f"layout={row['layout']} "
            f"mean={row['edge_agreement_mean']:.6f} "
            f"min={row['edge_agreement_min']:.6f}"
        )
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
