"""Reproduce the offline comparison on Emerald. Requires the local calibration export."""
import csv
import json
from statistics import mean

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import pauli_error

from src.cluster import create_linear_cluster
from src.cluster_confirm import ROOT, SHOTS, protocol
from src.cluster_emerald import noise_model, profile
from src.cluster_packing import evaluate
from src.cluster_two import estimate, measurements
from src.emerald_metrics import CAL


def study(*, extensions=False):
    path = protocol()["layout"]
    src = ROOT/"calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json"
    cal, nodes, edges = profile(src)
    if cal != str(CAL):
        raise ValueError("Check Emerald calibration")
    metrics = {o["dut_field"]: o["value"] for o in json.loads(src.read_text())["observations"]
               if not o["invalid"]}
    candidates = [(None, path), ("QB16", path[::-1]+["QB16"]), ("QB54", path+["QB54"])]
    if extensions:
        candidates = [(tip, path[::-1]+["QB16", tip]) for tip in ("QB8", "QB15")]
    for tip, p in candidates:
        n = len(p)
        for extra in ([False, True] if tip else [False]):
            state = create_linear_cluster(n, parallel=True)
            rate = 0.
            if extra:
                rate = metrics[f"characterization.model.{tip}.init_error:herald=measure.constant:measure=measure.constant"]
                pre = QuantumCircuit(n)
                pre.append(pauli_error([("X", rate), ("I", 1-rate)]).to_instruction(), [n-1])
                state = pre.compose(state)
            pair = measurements(state)
            sim = AerSimulator(method="stabilizer", noise_model=noise_model(p, nodes, edges),
                               max_parallel_threads=4)
            rows = []
            for i in range(10):
                seed = int(np.random.SeedSequence([20261213, n, i]).generate_state(1)[0])
                counts = sim.run(pair, shots=SHOTS, seed_simulator=seed).result().get_counts()
                rows.append(dict(n=n, tip=tip, extra_x=rate, seed=seed, shots_per_color=SHOTS,
                                 two_color=estimate(*counts, n).score,
                                 packing=evaluate(*counts, n).score,
                                 half_credit=evaluate(*counts, n, half_credit=True).score))
            print(n, tip, rate, [mean(r[k] for r in rows)
                                 for k in ("two_color", "packing", "half_credit")], flush=True)
            yield from rows


if __name__ == "__main__":
    data = [*study(), *study(extensions=True)]
    out = ROOT/"results/simulated/cluster_diagnostics/emerald_packing.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=data[0])
        writer.writeheader()
        writer.writerows(data)
