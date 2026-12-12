"""Descriptive run statistics, plots, and a separate Part 1 export."""

from __future__ import annotations

import csv
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev
from typing import Any, Sequence

from src.ghz_witness import (
    GME_THRESHOLD, estimate_witness, hoeffding_fidelity_lower_bound,
)

SUBMISSION_FIELDS = (
    "State type", "Method", "Result (entanglement)",
    "Threshold (to prove entanglement)",
    "Error bar (of different runs for your result)", "Margin",
    "Raw / processed", "optimizations",
)


def load_run_records(experiment_dir: str | Path) -> list[dict[str, Any]]:
    """Read all per job JSON records, including failed and incomplete jobs."""
    paths = sorted(Path(experiment_dir).glob("run_*.json"))
    if not paths:
        raise ValueError("no run records found")
    return [json.loads(path.read_text(encoding="utf-8")) for path in paths]


def summarize_single_run(record: dict[str, Any], alpha: float = 0.05) -> dict[str, Any]:
    """Report one complete pilot job without inventing across-run statistics.

    The confidence bound assumes independent shots and trusted measurements.
    Raw Z and X counts are retained in the returned report.
    """
    if record["status"] != "completed":
        raise ValueError(f"pilot run is not complete: {record['status']}")
    n_qubits = record["n_qubits"]
    z_counts = record["settings"]["Z"]["raw_counts"]
    x_counts = record["settings"]["X"]["raw_counts"]
    estimate = estimate_witness(z_counts, x_counts, n_qubits)
    return {
        "experiment_id": record["experiment_id"],
        "run_id": record["run_id"],
        "data_origin": record["data_origin"],
        "hardware_backend": record["hardware_backend"],
        "job_ids": record["job_ids"],
        "n_qubits": n_qubits,
        "p_z": estimate.p_z,
        "p_x": estimate.p_x,
        "fidelity_lower_bound": estimate.fidelity_lower_bound,
        "one_sided_confidence_level": 1 - alpha,
        "one_sided_confidence_lower_bound": hoeffding_fidelity_lower_bound(estimate, alpha),
        "shot_standard_error": estimate.standard_error,
        "entanglement_threshold": GME_THRESHOLD,
        "sample_standard_deviation_ddof1": "N/A",
        "margin": "N/A",
        "raw_counts": {"Z": dict(z_counts), "X": dict(x_counts)},
    }


def summarize_runs(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Summarize a completed independent run set with sample SD (ddof=1).

    The SD, SEM, and margin are descriptive. They are not a confidence claim
    or a substitute for accounting for measurement uncertainty and drift.
    """
    if len(records) < 2:
        raise ValueError("at least two independent runs are required for sample SD")
    incomplete = [(record["run_id"], record["status"]) for record in records
                  if record["status"] != "completed"]
    if incomplete:
        raise ValueError(f"run set is incomplete; retained statuses: {incomplete}")
    experiment_ids = {record["experiment_id"] for record in records}
    origins = {record["data_origin"] for record in records}
    if len(experiment_ids) != 1 or len(origins) != 1:
        raise ValueError("records must belong to one experiment and one data origin")
    run_ids = [record["run_id"] for record in records]
    if len(set(run_ids)) != len(run_ids):
        raise ValueError("duplicate run IDs")

    values = [float(record["fidelity_lower_bound"]) for record in records]
    average = mean(values)
    sample_sd = stdev(values)
    return {
        "experiment_id": next(iter(experiment_ids)),
        "data_origin": next(iter(origins)),
        "independent_runs": len(records),
        "mean_fidelity_lower_bound": average,
        "sample_standard_deviation_ddof1": sample_sd,
        "standard_error_of_mean": sample_sd / sqrt(len(records)),
        "entanglement_threshold": GME_THRESHOLD,
        "margin": (average - GME_THRESHOLD) / sample_sd if sample_sd > 0 else None,
        "margin_note": "undefined when sample standard deviation is zero" if sample_sd == 0 else None,
    }


def pooled_hoeffding_bound(
    records: Sequence[dict[str, Any]], alpha: float = 0.05
) -> dict[str, float]:
    """Bound the shot weighted average true witness across completed runs.

    The one sided guarantee assumes independent shots and trusted measurements.
    If state quality drifts, a bound above 0.5 implies at least one run was GME;
    it does not prove that every run was GME.
    """
    summarize_runs(records)
    n_qubits = records[0]["n_qubits"]
    if any(record["n_qubits"] != n_qubits for record in records):
        raise ValueError("records have different qubit counts")
    pooled_counts: dict[str, dict[str, int]] = {"Z": {}, "X": {}}
    for record in records:
        for basis in ("Z", "X"):
            for outcome, count in record["settings"][basis]["raw_counts"].items():
                pooled_counts[basis][outcome] = pooled_counts[basis].get(outcome, 0) + count
    estimate = estimate_witness(pooled_counts["Z"], pooled_counts["X"], n_qubits)
    return {
        "alpha": alpha,
        "pooled_fidelity_lower_bound_estimate": estimate.fidelity_lower_bound,
        "one_sided_fidelity_lower_bound": hoeffding_fidelity_lower_bound(estimate, alpha),
        "total_z_shots": estimate.shots_z,
        "total_x_shots": estimate.shots_x,
    }


def write_submission_template(path: str | Path) -> None:
    """Write a GHZ only row with experimental fields deliberately blank."""
    with Path(path).open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUBMISSION_FIELDS)
        writer.writeheader()
        writer.writerow({
            "State type": "GHZ-5",
            "Method": "Two-setting stabilizer witness",
            "Result (entanglement)": "",
            "Threshold (to prove entanglement)": GME_THRESHOLD,
            "Error bar (of different runs for your result)": "",
            "Margin": "",
            "Raw / processed": "Raw",
            "optimizations": "Star-topology-aware mapping",
        })


def write_hardware_submission(records: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Export a fresh GHZ row only after complete real hardware runs exist."""
    summary = summarize_runs(records)
    if summary["data_origin"] != "hardware":
        raise ValueError("only real hardware records may populate the submission row")
    if any(record["n_qubits"] != 5 for record in records):
        raise ValueError("the Part 1 GHZ row requires five qubits")
    with Path(path).open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUBMISSION_FIELDS)
        writer.writeheader()
        writer.writerow({
            "State type": "GHZ-5",
            "Method": "Two-setting stabilizer witness",
            "Result (entanglement)": summary["mean_fidelity_lower_bound"],
            "Threshold (to prove entanglement)": GME_THRESHOLD,
            "Error bar (of different runs for your result)": summary["sample_standard_deviation_ddof1"],
            "Margin": summary["margin"] if summary["margin"] is not None else "",
            "Raw / processed": "Raw",
            "optimizations": "Star-topology-aware mapping",
        })


def plot_measurement_histograms(record: dict[str, Any], path: str | Path) -> None:
    """Plot every observed outcome of one run, separately for Z and X."""
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(2, 1, figsize=(11, 7), constrained_layout=True)
    for axis, basis in zip(axes, ("Z", "X"), strict=True):
        counts = record["settings"][basis]["raw_counts"]
        outcomes = sorted(counts)
        axis.bar(outcomes, [counts[outcome] for outcome in outcomes])
        axis.set(title=f"{basis} basis | {record['data_origin']} | run {record['run_id']}",
                 xlabel="Measured bitstring", ylabel="Raw counts")
        axis.tick_params(axis="x", labelrotation=90)
    figure.savefig(path, dpi=160)
    plt.close(figure)


def plot_witness_runs(records: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Plot run estimates, sample mean and SD, and the GME threshold."""
    import matplotlib.pyplot as plt

    summary = summarize_runs(records)
    ordered = sorted(records, key=lambda record: record["run_id"])
    figure, axis = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
    axis.errorbar(
        [record["run_id"] for record in ordered],
        [record["fidelity_lower_bound"] for record in ordered],
        yerr=[record["standard_error"] for record in ordered],
        fmt="o-", capsize=3, label="Run estimate ± binomial SE",
    )
    axis.axhline(GME_THRESHOLD, color="tab:red", linestyle="--", label="GME threshold")
    axis.axhline(summary["mean_fidelity_lower_bound"], color="tab:green", label="Run mean")
    axis.errorbar(
        [len(ordered) + 1], [summary["mean_fidelity_lower_bound"]],
        yerr=[summary["sample_standard_deviation_ddof1"]],
        fmt="s", color="tab:green", capsize=5, label="Mean ± sample SD",
    )
    axis.set(title=f"GHZ witness | {summary['data_origin']}", xlabel="Independent run",
             ylabel="Estimated fidelity lower bound", ylim=(-0.1, 1.1))
    axis.legend()
    figure.savefig(path, dpi=160)
    plt.close(figure)


def plot_transpilation_comparison(comparison: dict[str, Any], path: str | Path) -> None:
    """Plot default versus explicit star mapping for each measurement basis."""
    import matplotlib.pyplot as plt

    metric_names = (
        ("depth", "Circuit depth"), ("total_gate_count", "Gate count"),
        ("two_qubit_gate_count", "Two qubit gates"), ("swap_operations", "SWAP operations"),
    )
    figure, axes = plt.subplots(2, 2, figsize=(9, 7), constrained_layout=True)
    for axis, (key, title) in zip(axes.flat, metric_names, strict=True):
        labels = ("Z default", "Z star", "X default", "X star")
        values = (
            comparison["default"]["Z"][key], comparison["star_mapping"]["Z"][key],
            comparison["default"]["X"][key], comparison["star_mapping"]["X"][key],
        )
        axis.bar(labels, values, color=("tab:gray", "tab:blue", "tab:gray", "tab:blue"))
        axis.set_title(title)
        axis.tick_params(axis="x", labelrotation=25)
    figure.savefig(path, dpi=160)
    plt.close(figure)
