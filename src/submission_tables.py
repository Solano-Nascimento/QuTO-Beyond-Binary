"""Rebuild both organizer tables strictly from archived hardware series."""
import csv
from collections import Counter
from math import isclose
from pathlib import Path
from statistics import mean, stdev

from src import cluster5_audit, cluster_confirm, ghz13_modular_series, ghz14_archive_audit
from src.ghz_witness import estimate_witness, hoeffding_fidelity_lower_bound

ROOT = Path(__file__).resolve().parents[1]
GHZ = ROOT / "results/processed/ghz"
BASE = "https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/notebooks/"
HEAD = ["State type", "Method", "Result (entanglement)", "Threshold (to prove entanglement)"]
PARTS = {1: ["Error bar (of different runs for your result)", "Margin", "Raw / processed", "optimizations"],
         2: ["Std-dev (of different runs for your result, atleast 10)", "Margin", "Raw / processed", "Link to notebook"]}
read = cluster_confirm.read


def zx(n):
    if n == 5:
        manifest = read(GHZ / "ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_run_manifest.json")
        paths = [r["raw_json"] for r in manifest["runs"]]
    else:
        paths = read(GHZ / "ghz10_garnet_tree_10runs_20261212T170123Z_ea3ab771_summary.json")["raw_record_paths"]
    pooled, jobs, scores = [Counter(), Counter()], [], []
    for path in paths:
        raw = read(ROOT / path)
        if raw["status"] != "completed" or raw["n_qubits"] != n or len(raw["job_ids"]) != 1:
            raise ValueError(f"Unexpected GHZ record {path}")
        jobs.extend(raw["job_ids"])
        counts = []
        for i, basis in enumerate(("Z", "X")):
            s = raw["settings"][basis]
            if not s["requested_shots"] == s["returned_shots"] == sum(s["raw_counts"].values()) == 1024:
                raise ValueError("Incomplete GHZ record")
            counts.append(s["raw_counts"])
            pooled[i].update(counts[-1])
        scores.append(estimate_witness(*counts, n).fidelity_lower_bound)
    return scores, hoeffding_fidelity_lower_bound(estimate_witness(*pooled, n)), jobs


def records(part):
    if part == 1:
        yield "GHZ-5", *zx(5)
        rows, bound = cluster5_audit.audit()
        yield "Cluster-5", [r[-2] for r in rows], bound.lower95, [r[2] for r in rows]
        from src.tomography_series import audit
        fresh, summary, _ = audit()
        yield ("GHZ-5 tomography", [r["linear_F"] for r in fresh],
               summary["pooled_lower95"], [r["job_id"] for r in fresh])
        from src.ghz5_mermin import audit as mermin_audit
        dedicated, result, _ = mermin_audit(False)
        yield ("GHZ-5 Mermin", [r["score"] for r in dedicated],
               result["pooled_lower95"], [r["job_id"] for r in dedicated])
        from src.qb5_analysis import paired_stats, load_stage
        from src.ghz5_mermin import penalty
        paired, _, _ = paired_stats(load_stage("paired"))
        optimized = paired[paired.arm == "F"]
        scores = optimized.M.tolist()
        yield "GHZ-5 Mermin timing", scores, mean(scores)-penalty(10), optimized.job_id.tolist()
    elif part == 2:
        yield "GHZ-10", *zx(10)
        for n, report in [(13, ghz13_modular_series.summarize()[0]), (14, ghz14_archive_audit.audit())]:
            runs = report["runs"]
            yield (f"GHZ-{n}", [r["score"] for r in runs], report["ten_runs"]["pooled_direct_95pct_lower"],
                   [job for r in runs for job in r["job_ids"]])
        from src.garnet_cluster_audit import audit as garnet_audit
        ids, stats = garnet_audit(15)
        yield "Cluster-15", stats["scores"], stats["pooled_lower95"], ids
        dest = cluster_confirm.DEST
        scores = cluster_confirm.audit(dest, cluster_confirm.protocol())
        summary = cluster_confirm.summarize(scores)
        jobs = [read(dest / f"run_{i:02}/job.json")["job_id"] for i in range(1, 11)]
        yield "Cluster-20", scores, summary["pooled_lower95"], jobs
        from src.cluster21_runner import audit as audit21
        fresh = audit21()
        primary = fresh["statistics"]["half_credit"]
        yield "Cluster-21", primary["scores"], primary["pooled_lower95"], fresh["job_ids"]
        from src.ghz_orthogonal_series import audit as orthogonal_audit
        batch = orthogonal_audit()
        for target, label in zip(("plus","minus","flipped_plus","flipped_minus"),
                                 ("+","-","X0 +","X0 -")):
            stat = batch["stats"][target]
            yield "GHZ-10 basis " + label, stat["scores"], stat["lower95"], batch["job_ids"]
    else:
        raise ValueError("Unknown challenge part")


def build(part):
    with (GHZ / f"GHZ_PART{part}_SUBMISSION.csv").open(encoding="utf-8-sig", newline="") as f:
        reference = {row[0]: row for row in list(csv.reader(f))[1:]}
    results, seen = [], set()
    basis_ids = None
    for name, scores, lower, jobs in records(part):
        size = 20 if name in ("GHZ-13", "GHZ-14") else 10
        basis = name.startswith("GHZ-10 basis ")
        shared = basis and basis_ids is not None and jobs == basis_ids
        if basis and basis_ids is None:
            basis_ids = jobs
        if len(scores) != 10 or len(jobs) != size or len(set(jobs)) != size or (seen.intersection(jobs) and not shared) or not all(jobs):
            raise ValueError(f"Missing or duplicate jobs in {name}")
        seen.update(jobs)
        avg, sd = mean(scores), stdev(scores)
        from src.ghz5_mermin import BOUND
        threshold = BOUND if name.startswith("GHZ-5 Mermin") else .5
        if not (lower > threshold and sd > 0):
            raise ValueError(f"Review series {name}")
        numbers = [avg, threshold, sd, (avg-threshold)/sd]
        if name == "GHZ-5 Mermin timing":
            method = "Five-party Mermin score (timing-optimized, conditional on local measurements)"
            details = ("QB4 analyser +60 ns. QB5 signed contrast down 55.42%, paired Holm flags 2 to 0. "
                       "Residual context dependence, locality unverified (QB5_OPTIMIZATION.md)")
        elif name == "GHZ-5 Mermin":
            method = "Five-party Mermin score (conditional local-measurement GME test)"
            details = "16 shuffled XY settings, QB3 star. QB5 context flags limit DI inference (MERMIN.md)"
        elif name == "GHZ-5 tomography":
            method = "Full Pauli tomography (linear GHZ+ fidelity)"
            details = "Fixed QB3 star, four CZ, 243 matched settings, 512 shots each"
        elif basis:
            method = "Target-specific Z/X GHZ witness (IQM Garnet, four-target family)"
        elif name.startswith("GHZ"):
            original = reference[name]
            if not all(isclose(float(a), b, rel_tol=1e-10) for a, b in zip(original[2:6], numbers)):
                raise ValueError(f"GHZ export mismatch for {name}")
            method, details = original[1], original[-1]
        else:
            method = "Two-colour stabilizer witness"
            details = "Star routing with 6 CZ per setting and logical bit remapping"
        if part == 1:
            if name == "GHZ-5":
                details += ". Matched controls: SPAM model loss 0.2252, dominant cause unresolved (LAGRANGE_ERRORS.md)"
            elif name == "GHZ-5 tomography":
                details += ". Separate Z/X controls only, no tomography-wide attribution (LAGRANGE_ERRORS.md)"
        if part == 2:
            details = BASE + "part2_resonance.ipynb"
            if name == "Cluster-15":
                method = "Half-credit stabilizer witness (parallel CZ, IQM Garnet)"
            elif name == "Cluster-21":
                method = "Half-credit stabilizer witness (parallel CZ, IQM Emerald)"
            elif name == "Cluster-20":
                method += " (parallel CZ, IQM Emerald)"
        results.append(dict(state=name, scores=scores, lower95=lower, job_ids=jobs,
                            row=[name, method, *numbers, "Raw", details]))
    return results


def table(part, results):
    return [HEAD + PARTS[part], *[r["row"] for r in results]]


if __name__ == "__main__":
    tables = {i: table(i, build(i)) for i in (1, 2)}
    for i, rows in tables.items():
        with (ROOT / f"submission/PART_{i}.csv").open("w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
