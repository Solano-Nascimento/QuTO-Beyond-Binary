"""Offline stabilizer syndromes from archived Emerald histograms. No submission."""
import argparse
import csv
import json
from collections import Counter
from math import prod
from pathlib import Path

from src.cluster_emerald import profile
from src.cluster_two import estimate

ROOT = Path(__file__).resolve().parents[1] / "results"
PILOT = "cluster_batches/b72687f4d6314e6a9b20cf295b62989a"
SERIES = "cluster_confirmation/emerald20_v1"


def support(path, i):
    """Keep the X site distinct, treating the two Z neighbors as unordered."""
    return path[i], tuple(sorted(path[j] for j in (i-1, i+1) if 0 <= j < len(path)))


def readout_only(channels):
    """Odd parity probability for uniform ideal even parity and independent readout."""
    channels = tuple(channels)
    parity = prod(1-a-b for a, b in channels) + prod(b-a for a, b in channels)
    return (1-parity)/2


def ideal_readout_pass(channels, color):
    """Exact joint pass rate with perfect preparation and independent asymmetric readout.

    The state is uniform over Z bits. Each ideal X bit is the XOR of its Z neighbors.
    Carry the shared Z bit and its flip across adjacent checks. Missing Zs are zero.
    """
    def states(i):
        if not 0 <= i < len(channels):
            return {(0, 0): 1.0}
        return {(z, flip): 0.5 * (err if flip else 1-err)
                for z, err in enumerate(channels[i]) for flip in (0, 1)}

    left = states(color-1)
    for i in range(color, len(channels), 2):
        right = Counter()
        for (z, flip), mass in left.items():
            for (w, other), prob in states(i+1).items():
                rate = channels[i][z ^ w]
                right[w, other] += mass * prob * (rate if flip ^ other else 1-rate)
        left = right
    return sum(left.values())


def syndromes(counts, n, color):
    """Return a histogram of failed logical generator sets, including the empty set."""
    masks = {i: sum(1 << j for j in range(max(0, i-1), min(n, i+2)))
             for i in range(color, n, 2)}
    hist = Counter()
    for bits, count in counts.items():
        if len(bits) != n or set(bits) - set("01") or type(count) is not int or count < 0:
            raise ValueError("Invalid count")
        x = int(bits, 2)
        hist[frozenset(i for i, mask in masks.items() if (x & mask).bit_count() % 2)] += count
    return hist


def load_data(calibration, root=ROOT / "raw"):
    paths, pooled, ids = {}, {}, set()
    folders = [root / SERIES / f"run_{i:02}" for i in range(1, 11)] + [root / PILOT]
    for folder in folders:
        def read(name):
            return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        plan, raw, saved = read("plan"), read("raw"), read("estimate")
        uid = read("job")["job_id"]
        sizes = (22, 24) if folder == folders[-1] else (20,)
        experiments = plan.get("experiments", [plan])
        if (not uid or uid in ids or plan["backend"] != "emerald" or plan["shots"] != 4096
                or plan["snapshot"] != calibration or plan["live_calibration"] != calibration
                or raw["calibration_ids"] != [calibration] * (2*len(sizes))
                or len(experiments) != len(sizes) or len(raw["counts"]) != 2*len(sizes)):
            raise ValueError(f"Archive or calibration mismatch in {folder}")
        ids.add(uid)
        for k, (exp, n) in enumerate(zip(experiments, sizes)):
            path = exp["layout"]
            if (len(path) != n or len(set(path)) != n or paths.setdefault(n, path) != path
                    or len(exp["settings"]) != 2):
                raise ValueError("Layout mismatch")
            pair = raw["counts"][2*k:2*k+2]
            result = estimate(*pair, n)
            expected = saved if n == 20 else saved[str(n)]
            if result.shots != (4096, 4096) or list(result.probabilities) != expected["probabilities"]:
                raise ValueError("Stored score inputs disagree")
            for color, setting in enumerate(exp["settings"]):
                mapping = [{"logical": i, "initial": q, "final": q} for i, q in enumerate(path)]
                if (setting["basis"] != "cluster_" + ("XZ", "ZX")[color]*(n//2)
                        or setting["physical_mapping"] != mapping):
                    raise ValueError("Unexpected measurement order")
                pooled.setdefault(n, [Counter(), Counter()])[color].update(pair[color])
    return paths, pooled


def analyze(paths, pooled, nodes, edges):
    common = set.intersection(*({support(paths[n], i) for i in range(n)} for n in (22, 24)))
    rows, summary = [], []
    for n, path in paths.items():
        hists = [syndromes(counts, n, c) for c, counts in enumerate(pooled[n])]
        shared = {i for i in range(n) if n != 20 and support(path, i) in common}
        bound = estimate(*pooled[n], n)
        loss = sum(sum(v for failed, v in h.items() if failed & shared)/h.total() for h in hists)
        channels = [nodes[q][:2] for q in path]
        predicted = sum(ideal_readout_pass(channels, c) for c in (0, 1))-1
        summary.append(dict(n=n, shots_per_basis=bound.shots[0], score=bound.score,
                            ideal_prep_readout_score=predicted,
                            shared_checks=len(shared) if shared else None,
                            shared_loss=loss if shared else None,
                            other_only_loss=1-bound.score-loss if shared else None))
        for i in range(n):
            q, neighbors = support(path, i)
            hist = hists[i % 2]
            fail = sum(v for failed, v in hist.items() if i in failed)/hist.total()
            proxy = readout_only(nodes[v][:2] for v in (q, *neighbors))
            rows.append(dict(n=n, logical=i, x=q, z=" ".join(neighbors),
                             shared_22_24=i in shared if n != 20 else None,
                             failure=fail, sole_failure=hist[frozenset([i])]/hist.total(),
                             readout_only=proxy, excess=fail-proxy,
                             incident_cz_infidelity_sum=sum(edges[q, v] for v in neighbors)))
    return rows, summary


def sensitivity(paths, nodes, edges):
    """Compare two candidate layouts at fixed gate noise scales, without fitting."""
    from src.cluster_emerald import choose
    from src.cluster_tradeoff import sample

    def scaled(factor):
        return ({q: (a, b, e*factor) for q, (a, b, e) in nodes.items()},
                {pair: e*factor for pair, e in edges.items()})

    alternative = choose(*scaled(0.5), 22, width=2048)
    for label, path in [("control20", paths[20]), ("original22", paths[22]),
                        ("alternative22", alternative)]:
        for factor in (0.5, 1, 1.5):
            score, se = sample(path, *scaled(factor), {}, spacing=2, shots=131072, seed=42)
            yield dict(layout=label, gate_scale=factor, score=score, sampling_se=se,
                       path=" ".join(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "processed" / "cluster_diagnostics")
    args = parser.parse_args()
    calibration, nodes, edges = profile(args.snapshot)
    paths, pooled = load_data(calibration)
    rows, summary = analyze(paths, pooled, nodes, edges)
    args.out.mkdir(exist_ok=True, parents=True)
    for name, table in [("generators", rows), ("comparison", summary),
                        ("gate_sensitivity", list(sensitivity(paths, nodes, edges)))]:
        with (args.out / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=table[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    for item in summary:
        print(item)


if __name__ == "__main__":
    main()
