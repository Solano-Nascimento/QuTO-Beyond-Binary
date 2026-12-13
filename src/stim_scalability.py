"""Offline large-scale stabilizer-state witness sweep using Stim."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import stim

from src.graph_state import bipartition, grid_edges


def graph_state_circuit(n: int, edges: list[tuple[int, int]],
                       selected: tuple[int, ...],
                       cz_error: float,
                       readout_error: float,
                       seed: int,
                       shots: int) -> float:
    circuit = stim.Circuit()
    circuit.append("H", range(n))
    for a, b in edges:
        circuit.append("CZ", [a, b])
        if cz_error:
            circuit.append("DEPOLARIZE2", [a, b], cz_error)
    for vertex in selected:
        circuit.append("H", vertex)
    if readout_error:
        circuit.append("X_ERROR", range(n), readout_error)
    circuit.append("M", range(n))
    del seed
    samples = circuit.compile_sampler().sample(shots=shots)

    adjacency = [set() for _ in range(n)]
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)

    passed = 0
    for outcome in samples:
        bits = np.asarray(outcome, dtype=np.uint8)
        if all(
            (int(bits[vertex]) + sum(int(bits[neighbor]) for neighbor in adjacency[vertex])) % 2 == 0
            for vertex in selected
        ):
            passed += 1
    return passed / shots


def ghz_circuit(n: int, equatorial: bool,
                cz_error: float,
                readout_error: float,
                seed: int,
                shots: int) -> float:
    circuit = stim.Circuit()
    circuit.append("H", 0)
    for target in range(1, n):
        circuit.append("CX", [target - 1, target])
        if cz_error:
            circuit.append("DEPOLARIZE2", [target - 1, target], cz_error)
    if equatorial:
        circuit.append("H", range(n))
    if readout_error:
        circuit.append("X_ERROR", range(n), readout_error)
    circuit.append("M", range(n))
    del seed
    samples = circuit.compile_sampler().sample(shots=shots)

    passed = 0
    for outcome in samples:
        bits = np.asarray(outcome, dtype=np.uint8)
        if equatorial:
            if int(bits.sum()) % 2 == 0:
                passed += 1
        elif np.all(bits == bits[0]):
            passed += 1
    return passed / shots


def run_sweep(family: str,
              ns: list[int],
              cz_error: float,
              readout_error: float,
              shots: int,
              reps: int,
              seed: int) -> list[dict]:
    rows = []
    for n in ns:
        if family == "linear":
            edges = [(i, i + 1) for i in range(n - 1)]
        elif family == "grid":
            side = int(round(n ** 0.5))
            edges = list(grid_edges(side, side))
            n = side * side
        elif family == "ghz":
            edges = []
        else:
            raise ValueError("family must be linear, grid or ghz")

        if family == "ghz":
            even = []
            odd = []
            for rep in range(reps):
                even.append(ghz_circuit(n, False, cz_error, readout_error, seed + rep * 1009, shots))
                odd.append(ghz_circuit(n, True, cz_error, readout_error, seed + rep * 1009 + 1, shots))
        else:
            even_selected, odd_selected = bipartition(n, list(edges))
            even = []
            odd = []
            for rep in range(reps):
                even.append(graph_state_circuit(n, list(edges), even_selected,
                                                cz_error, readout_error,
                                                seed + rep * 1009, shots))
                odd.append(graph_state_circuit(n, list(edges), odd_selected,
                                               cz_error, readout_error,
                                               seed + rep * 1009 + 1, shots))

        mean_even = float(np.mean(even))
        mean_odd = float(np.mean(odd))
        score = mean_even + mean_odd - 1
        rows.append({
            "family": family,
            "n": n,
            "cz_error": cz_error,
            "readout_error": readout_error,
            "shots_per_setting": shots,
            "reps": reps,
            "even_pass": mean_even,
            "odd_pass": mean_odd,
            "score": score,
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=("linear", "grid", "ghz"), default="linear")
    parser.add_argument("--ns", nargs="+", type=int, default=[10, 20, 50, 100])
    parser.add_argument("--cz-error", type=float, default=0.006)
    parser.add_argument("--readout-error", type=float, default=0.015)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261213)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    if not 0 <= args.cz_error <= 1 or not 0 <= args.readout_error <= 1:
        raise SystemExit("Error rates must be in [0,1]")
    rows = run_sweep(args.family, args.ns, args.cz_error, args.readout_error,
                     args.shots, args.reps, args.seed)
    out = args.out or Path(
        f"results/simulated/cluster_diagnostics/stim_{args.family}_scalability.csv"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(
            f"{row['family']} n={row['n']} "
            f"score={row['score']:.6f} "
            f"even={row['even_pass']:.6f} odd={row['odd_pass']:.6f}"
        )
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
