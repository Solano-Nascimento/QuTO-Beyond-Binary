"""Read-only ten-run statistics for matched GHZ-13 modular Garnet jobs."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, stdev

from src.ghz13_modular_handoff import ORDER, ROOT, SHOTS
from src.ghz_filter import estimate

RAW = ROOT / "results/raw/ghz"
PROCESSED = ROOT / "results/processed/ghz"
PILOT = RAW / "ghz13_garnet_modular_pilot_20261212T184411Z_01bdf957"


def _read_run(directory: Path, expected_fingerprints: dict[str, str]) -> dict:
    preflight = json.loads((directory / "preflight.json").read_text())
    prior = json.loads((directory / "summary.json").read_text())
    batches = [json.loads((directory / f"batch_{i}_completed.json").read_text())
               for i in (0, 1)]
    if (preflight["backend"] != "garnet" or preflight["n_qubits"] != 13 or
            preflight["k"] != 13 or preflight["topology"] != "tree" or
            preflight["total_requested_shots"] != 8192 or
            preflight["heralding_mode"] != "NONE" or
            preflight["postselection"] or preflight["readout_mitigation"] or
            preflight["calibration_set_id"] != batches[0]["result_calibration_set_id"] or
            preflight["calibration_set_id"] != batches[1]["result_calibration_set_id"] or
            any(batch["heralding_mode"] != "none" for batch in batches) or
            {item["setting"]: item["native_circuit_sha256"] for item in preflight["settings"]}
            != expected_fingerprints):
        raise ValueError(f"Protocol mismatch in {directory}")
    counts = []
    for name in ORDER:
        item = json.loads((directory / f"{name}_counts.json").read_text())
        if (item["setting"] != name or item["returned_shots"] != SHOTS[name] or
                sum(item["raw_counts"].values()) != SHOTS[name]):
            raise ValueError(f"Incomplete matched {name} counts in {directory}")
        counts.append(item["raw_counts"])
    witness = estimate(counts, 13, 13, alpha=.05, logical_to_classical=range(13))
    if (abs(witness.score - prior["modular_witness_score"]) > 1e-12 or
            abs(witness.lower - prior["one_sided_95pct_lower"]) > 1e-12):
        raise ValueError(f"Saved summary differs from raw counts in {directory}")
    return {
        "experiment_id": preflight["experiment_id"], "directory": str(directory.relative_to(ROOT)),
        "job_ids": [batch["job_id"] for batch in batches],
        "calibration_set_id": preflight["calibration_set_id"],
        "p_z": witness.p_z, "coherence_filter": witness.coherence_filter,
        "score": witness.score, "direct_95pct_lower": witness.lower,
        "certified": witness.lower > .5,
        "qpu_execution_seconds": sum(batch["qpu_execution_seconds"] for batch in batches),
        "counts": counts,
    }


def _section(runs: list[dict]) -> dict:
    pooled = [dict(sum((Counter(run["counts"][i]) for run in runs), Counter()))
              for i in range(len(ORDER))]
    witness = estimate(pooled, 13, 13, alpha=.05, logical_to_classical=range(13))
    scores = [run["score"] for run in runs]
    return {
        "runs": len(runs), "mean_score": mean(scores),
        "sample_sd_score": stdev(scores) if len(runs) > 1 else None,
        "margin_above_half": mean(scores) - .5,
        "challenge_margin_in_sample_sd_units": ((mean(scores) - .5) / stdev(scores)
                                                 if len(runs) > 1 and stdev(scores) else None),
        "pooled_p_z": witness.p_z, "pooled_score": witness.score,
        "pooled_direct_95pct_penalty": witness.penalty,
        "pooled_direct_95pct_lower": witness.lower,
        "certified_runs": sum(run["certified"] for run in runs),
        "qpu_execution_seconds": sum(run["qpu_execution_seconds"] for run in runs),
        "shots_per_setting": list(witness.shots),
    }


def summarize() -> tuple[dict, list[dict]]:
    followups = sorted(RAW.glob("ghz13_garnet_modular_followup_*/summary.json"))
    if len(followups) != 9:
        raise ValueError(f"Expected exactly 9 complete follow-ups, found {len(followups)}")
    pilot_preflight = json.loads((PILOT / "preflight.json").read_text())
    fingerprints = {item["setting"]: item["native_circuit_sha256"]
                    for item in pilot_preflight["settings"]}
    runs = [_read_run(PILOT, fingerprints)] + [
        _read_run(path.parent, fingerprints) for path in followups]
    job_ids = [job_id for run in runs for job_id in run["job_ids"]]
    if len(job_ids) != 20 or len(set(job_ids)) != 20:
        raise ValueError("Missing or duplicate job ID")
    if len({run["calibration_set_id"] for run in runs}) != 1:
        raise ValueError("Calibration changed across confirmation series")
    report = {
        "data_origin": "archived_hardware_counts_only", "qpu_jobs_submitted_by_analysis": 0,
        "n_qubits": 13, "k": 13, "topology": "tree", "calibration_set_id":
            runs[0]["calibration_set_id"],
        "pilot_included": True, "ten_runs": _section(runs),
        "nine_followups_only": _section(runs[1:]),
        "runs": [{key: value for key, value in run.items() if key != "counts"}
                 for run in runs],
    }
    return report, runs


def save(report: dict, runs: list[dict]) -> Path:
    path = PROCESSED / "ghz13_garnet_modular_10runs_summary.json"
    with path.open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    csv_path = PROCESSED / "ghz13_garnet_modular_10runs.csv"
    with csv_path.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, lineterminator="\n", fieldnames=(
            "experiment_id", "directory", "job_ids", "calibration_set_id", "p_z",
            "coherence_filter", "score", "direct_95pct_lower", "certified",
            "qpu_execution_seconds"))
        writer.writeheader()
        for run in report["runs"]:
            writer.writerow({**run, "job_ids": json.dumps(run["job_ids"])})
    manifest = {
        "data_origin": "archived_hardware_counts_only", "qpu_jobs_submitted_by_analysis": 0,
        "pilot_included": True, "n_qubits": 13, "k": 13,
        "ordered_settings": list(ORDER),
        "shots_per_setting_per_run": {name: SHOTS[name] for name in ORDER},
        "total_jobs": 20, "calibration_set_id": report["calibration_set_id"],
        "runs": [],
    }
    for index, run in enumerate(runs, 1):
        directory = ROOT / run["directory"]
        preflight = json.loads((directory / "preflight.json").read_text())
        manifest["runs"].append({
            "run_index": index, "is_original_pilot": index == 1,
            "experiment_id": run["experiment_id"], "job_ids": run["job_ids"],
            "raw_directory": run["directory"],
            "raw_count_files": [str((directory / f"{name}_counts.json").relative_to(ROOT))
                                for name in ORDER],
            "circuit_qpy_sha256": preflight["submitted_circuits_qpy_sha256"],
            "native_circuit_fingerprints": {
                item["setting"]: item["native_circuit_sha256"]
                for item in preflight["settings"]},
            "calibration_set_id": run["calibration_set_id"],
            "qpu_execution_seconds": run["qpu_execution_seconds"],
        })
    manifest_path = PROCESSED / "ghz13_garnet_modular_10runs_manifest.json"
    with manifest_path.open("x") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    official_path = PROCESSED / "ghz13_garnet_modular_10runs_part2.csv"
    with official_path.open("x", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("State type", "Method", "Result (entanglement)",
                         "Threshold (to prove entanglement)", "Std-dev", "Margin",
                         "Raw / processed", "Link to notebook"))
        ten = report["ten_runs"]
        writer.writerow(("GHZ-13", "k=13 modular GHZ fidelity witness (Tree, IQM Garnet)",
                         ten["mean_score"], 0.5, ten["sample_sd_score"],
                         ten["challenge_margin_in_sample_sd_units"], "Raw",
                         "notebooks/ghz13_modular_10run_analysis.ipynb"))
    _plots(runs)
    return path


def _plots(runs: list[dict]) -> None:
    import matplotlib.pyplot as plt

    x = list(range(1, len(runs) + 1))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(x, [run["score"] for run in runs], "o-", label="Modular score")
    ax.plot(x, [run["direct_95pct_lower"] for run in runs], "s--",
            label="One-sided 95% lower")
    ax.axhline(.5, color="firebrick", linestyle=":", label="GME threshold")
    ax.set(xlabel="Independent run (1 = original pilot)", ylabel="Fidelity witness",
           xticks=x, title="Garnet GHZ-13 modular witness, k=13")
    ax.legend()
    fig.tight_layout()
    fig.savefig(PROCESSED / "ghz13_garnet_modular_10runs_scores.png", dpi=180)
    plt.close(fig)

    from src.ghz_filter import plan

    _, settings = plan(13, 13)
    signed_parities = []
    for run in runs:
        row = []
        for setting, counts in zip(settings[1:], run["counts"][1:], strict=True):
            shots = sum(counts.values())
            even = sum(value for bits, value in counts.items()
                       if bits.count("1") % 2 == 0)
            row.append(setting.sign * (2 * even / shots - 1))
        signed_parities.append(row)
    averages = [mean(row[j] for row in signed_parities) for j in range(13)]
    deviations = [stdev(row[j] for row in signed_parities) for j in range(13)]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.errorbar(range(13), averages, yerr=deviations, fmt="o-", capsize=3)
    ax.axhline(0, color="gray", linewidth=.8)
    ax.set(xlabel="Equatorial setting E_j", ylabel="Signed parity (mean ± sample SD)",
           xticks=range(13), title="Garnet GHZ-13 modular setting responses")
    fig.tight_layout()
    fig.savefig(PROCESSED / "ghz13_garnet_modular_10runs_settings.png", dpi=180)
    plt.close(fig)
