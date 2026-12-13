"""Read the integrated 21/22 archives directly from Git, without changing branches."""
from collections import Counter
import json
from math import ceil, log
from subprocess import check_output

from src.cluster_diagnostics import syndromes
from src.cluster_packing import evaluate, packing
from src.cluster_two import estimate

REV = "a5e4913a422488f19649ef3a340ef536e0facb7b"


def read(path):
    return json.loads(check_output(["git", "show", f"{REV}:results/{path}"]))


def loss(failed):
    return (0, 1, .5)[min(packing(failed), 2)]


def main():
    a = read("processed/emerald21_v2_c4624b70.json")
    b = read("processed/cluster22_matched_c4624b70/confirmation.json")
    if a["layout"] + ["QB8"] != b["experiment"]["layout"] or a["snapshot"] != b["snapshot"]:
        raise ValueError("Check layout and calibration")
    seen = set()
    for n, series in [(21, "emerald21_v2_c4624b70"), (22, "emerald22_qb8_c4624b70")]:
        root = f"raw/cluster_confirmation/{series}"
        summary = read(root+"/summary.json")
        pooled = [Counter(), Counter()]
        if len(summary["job_ids"]) != 10:
            raise ValueError("Incomplete series")
        for i, uid in enumerate(summary["job_ids"], 1):
            raw = read(f"{root}/run_{i:02}/raw.json")
            names = ["cluster_" + (s*11)[:n] + ("_QB8" if n == 22 else "") for s in ("XZ","ZX")]
            if (not uid or uid in seen or raw["job_id"] != uid or not raw["success"]
                    or raw["names"] != names or raw["calibration_ids"] != [a["snapshot"]]*2
                    or len(raw["counts"]) != 2 or any(sum(h.values()) != 4096 for h in raw["counts"])):
                raise ValueError(f"Check {series} run {i}")
            seen.add(uid)
            for total, counts in zip(pooled, raw["counts"]):
                total.update(counts)
        base = estimate(*pooled, n)
        half = evaluate(*pooled, n, half_credit=True)
        for key, result in (("two_color", base), ("half_credit", half)):
            if abs(summary["statistics"][key]["pooled_lower95"] - result.lower95) > 1e-10:
                raise ValueError("Stored lower limit mismatch")
        # Accounting only. Removing checks does not preserve the GME test.
        shared = extra = 0
        for color, counts in enumerate(pooled):
            for failed, freq in syndromes(counts, n, color).items():
                common = loss(failed.intersection(range(20)))
                shared += freq*common
                extra += freq*(loss(failed)-common)
        if abs(1-(shared+extra)/40960-half.score) > 1e-10:
            raise ValueError("Loss decomposition mismatch")
        print(n, dict(original=base.score, half=half.score, lower=half.lower95,
                      shared_loss=shared/40960, tip_increment=extra/40960,
                      jobs_at_same_mean=ceil(log(20)/(4096*(half.score-.5)**2))
                      if half.score > .5 else None))


def simulate():
    """Equal budget on the actual QB8 path using the older local noise proxy."""
    from pathlib import Path
    from statistics import mean
    import numpy as np
    from qiskit_aer import AerSimulator
    from src.cluster import create_linear_cluster
    from src.cluster_emerald import noise_model, profile
    from src.cluster_random import random_score, random_settings
    from src.cluster_two import measurements

    layout = read("processed/cluster22_matched_c4624b70/confirmation.json")["experiment"]["layout"]
    snapshot = Path("calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json")
    cal, nodes, edges = profile(snapshot)
    print("Simulation only. Historical calibration", cal)
    sim = AerSimulator(method="stabilizer", noise_model=noise_model(layout, nodes, edges),
                       max_parallel_threads=4)
    state = create_linear_cluster(22, parallel=True)
    for k in (2, 512, 1024, 2048):
        bounds = []
        for rep in range(5):
            seed, sample = map(int, np.random.SeedSequence([20261213, 22, k, rep]).generate_state(2))
            if k == 2:
                circuits = measurements(state)
            else:
                settings = random_settings(state, k, seed, 8192//k)
                circuits = [s["circuit"] for s in settings]
            counts = sim.run(circuits, shots=8192//k, seed_simulator=sample).result().get_counts()
            bounds.append(evaluate(*counts, 22, half_credit=True).lower95 if k == 2
                          else random_score(settings, counts)["lower"])
        print(k, mean(bounds), bounds, flush=True)


def preflight():
    """Compile the first 1,024-mask simulation draw on an offline IQM backend."""
    import numpy as np
    from iqm.qiskit_iqm import IQMFakeAphrodite
    from qiskit import transpile
    from src.cluster import create_linear_cluster
    from src.cluster_random import random_settings
    from src.hardware.runner_v2 import _serialize
    backend = IQMFakeAphrodite()
    path = read("processed/cluster22_matched_c4624b70/confirmation.json")["experiment"]["layout"]
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    layout = [names.index(q) for q in path]
    seed = int(np.random.SeedSequence([20261213, 22, 1024, 0]).generate_state(2)[0])
    settings = random_settings(create_linear_cluster(22, parallel=True), 1024, seed, 8)
    prefixes, depths = set(), Counter()
    for offset in range(0, 1024, 64):
        batch = settings[offset:offset+64]
        circuits = transpile([s["circuit"] for s in batch], backend, initial_layout=layout,
                             seed_transpiler=42, routing_method="none", optimization_level=1,
                             num_processes=1)
        for s, c in zip(batch, circuits, strict=True):
            wires = {c.find_bit(op.clbits[0]).index: c.find_bit(op.qubits[0]).index
                     for op in c.data if op.operation.name == "measure"}
            ops = c.count_ops()
            if (c.name != s["label"] or ops.get("cz") != 21 or ops.get("barrier") != 1
                    or ops.get("swap") or wires != dict(enumerate(layout))):
                raise ValueError(s["label"])
            prefixes.add(_serialize(c, stop_at_first_barrier=True))
            depths[c.depth()] += 1
    if len(prefixes) != 1:
        raise ValueError("Preparation mismatch")
    print("Mock preflight", seed, depths, "distinct masks", len({s["info"]["mask"] for s in settings}))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    main()
    if args.simulate:
        simulate()
    if args.preflight:
        preflight()
