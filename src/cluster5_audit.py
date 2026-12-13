"""Rebuild the LAGRANGE Part 1 draft offline from the frozen team archives."""
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, stdev

from src.cluster_two import estimate

ROOT = Path(__file__).resolve().parents[1] / "results"
BATCHES = ("cluster5_lagrange_pilot_20261213-041730", "cluster5_lagrange_9reps_20261213-041920")
GHZ = "ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_part1.csv"
SHOTS = 2048


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def audit(raw=ROOT / "raw"):
    ids, rows, pooled = set(), [], [Counter(), Counter()]
    reference = None
    for batch, size in zip(BATCHES, (1, 9)):
        folder = raw / batch
        manifest = read(folder / "manifest.json")
        settings = manifest["settings"]
        require(manifest["backend"] == "Links Foundation Spark at Polito", "Wrong backend")
        require(manifest["same_preparation_prefix"] and len(settings) == 2, "Preparation mismatch")
        if reference is None:
            reference = settings
        require(settings == reference, "Protocol changed after pilot")
        for s, label, basis, digest in zip(settings, ("even", "odd"), ("XZXZX", "ZXZXZ"),
                                           ("3b31d6dd17991a3f", "2ed3dd8efe5d9ede")):
            require(s["label"] == label and s["info"]["basis_logical_order"] == basis
                    and s["shots"] == SHOTS and s["cz"] == 6 and s["depth"] == 14
                    and s["prep_hash"] == "38abeedfc41c78e9" and s["circuit_hash"] == digest,
                    "Unexpected circuit metadata")
            wiring = sorted((m["clbit"], m["physical"]) for m in s["clbit_to_physical"])
            require(wiring == list(enumerate([0, 1, 3, 2, 4])), "Wrong classical mapping")
        ordered = read(folder / "ordered_counts.json")
        require(ordered["labels"] == ["even", "odd"] and len(ordered["repetitions"]) == size
                and len(manifest["jobs"]) == len(list(folder.glob("job_*.json"))) == size,
                "Incomplete batch")
        for i, job in enumerate(manifest["jobs"]):
            data = read(folder / f"job_{i:03d}_rep{i:02d}.json")
            uid = job["job_id"]
            require(uid and uid not in ids and uid == data["job_id"], "Duplicate or mismatched ID")
            ids.add(uid)
            require(job["rep"] == data["rep"] == i and job["status"] == "collected"
                    and job["settings"] == [0, 1] and job["shots"] == SHOTS
                    and len(data["results"]) == 2, "Invalid repetition")
            pair = []
            for k, result in enumerate(data["results"]):
                counts = result["counts"]
                require(result["setting"] == k and result["label"] == settings[k]["label"]
                        and result["requested_shots"] == result["returned_shots"] == sum(counts.values()) == SHOTS
                        and counts == ordered["repetitions"][str(i)][k], "Invalid setting or counts")
                pair.append(counts)
                pooled[k].update(counts)
            bound = estimate(*pair, 5)
            rows.append([batch, i, uid, *bound.probabilities, bound.score, bound.lower95])
    return rows, estimate(*pooled, 5)


def main():
    rows, pooled = audit()
    scores = [row[-2] for row in rows]
    avg, sd = mean(scores), stdev(scores)
    with (ROOT / "processed" / "ghz" / GHZ).open(encoding="utf-8-sig", newline="") as f:
        header, ghz = csv.reader(f)
    cluster = ["Cluster-5", "Two-colour stabilizer witness", avg, 0.5, sd, (avg - 0.5) / sd,
               "Raw", "Star routing with 6 CZ per setting and logical bit remapping"]
    out = ROOT / "processed" / "lagrange"
    out.mkdir(exist_ok=True, parents=True)
    for name, table in [
        ("part1_draft.csv", [header, ghz, cluster]),
        ("cluster5_runs.csv", [["batch", "rep", "job_id", "p_even", "p_odd", "score", "lower95"], *rows]),
    ]:
        with (out / name).open("w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(table)
    print(cluster, pooled)
    print("Passing individual limits", sum(r[-1] > 0.5 for r in rows))
    print("Excluding pilot (sensitivity only)", mean(scores[1:]), stdev(scores[1:]))


if __name__ == "__main__":
    main()
