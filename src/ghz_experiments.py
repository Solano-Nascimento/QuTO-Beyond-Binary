"""Independent GHZ witness jobs with immediate raw JSON and CSV persistence."""

from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from src.ghz_lagrange import circuit_metrics, transpile_ghz_measurements
from src.ghz_witness import estimate_witness

CSV_FIELDS = (
    "experiment_id", "run_id", "data_origin", "status", "hardware_backend",
    "job_ids", "timestamp_utc", "n_qubits", "physical_qubit_mapping",
    "measurement_basis", "requested_shots", "returned_shots", "raw_counts",
    "p_z", "p_x", "fidelity_lower_bound", "standard_error",
    "circuit_depth", "two_qubit_gate_count", "swap_operations",
)


def experiment_plan(n_qubits: int = 5, independent_runs: int = 10, shots: int = 1024) -> dict[str, int]:
    """Return the number of jobs, circuit executions, and requested shots."""
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 1
           for value in (n_qubits, independent_runs, shots)) or n_qubits < 2:
        raise ValueError("n_qubits must be >= 2; runs and shots must be positive integers")
    return {
        "independent_jobs": independent_runs,
        "circuits_per_job": 2,
        "circuit_executions": 2 * independent_runs,
        "shots_per_circuit": shots,
        "total_requested_shots": 2 * independent_runs * shots,
    }


def _origin(backend: Any) -> str:
    from iqm.qiskit_iqm.iqm_provider import IQMBackend

    return "hardware" if isinstance(backend, IQMBackend) else "simulated"


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _save_record(record: dict[str, Any], directory: Path) -> None:
    """Create a fresh file for each run; never replace an earlier job record."""
    stem = f"run_{record['run_id']:03d}"
    json_path, csv_path = directory / f"{stem}.json", directory / f"{stem}.csv"
    with json_path.open("x", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
        handle.write("\n")

    with csv_path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for basis in ("Z", "X"):
            setting = record["settings"][basis]
            writer.writerow({
                "experiment_id": record["experiment_id"],
                "run_id": record["run_id"],
                "data_origin": record["data_origin"],
                "status": record["status"],
                "hardware_backend": record["hardware_backend"],
                "job_ids": json.dumps(record["job_ids"]),
                "timestamp_utc": record["timestamp_utc"],
                "n_qubits": record["n_qubits"],
                "physical_qubit_mapping": json.dumps(record["physical_qubit_mapping"]),
                "measurement_basis": basis,
                "requested_shots": setting["requested_shots"],
                "returned_shots": setting["returned_shots"],
                "raw_counts": json.dumps(setting["raw_counts"], sort_keys=True),
                "p_z": record["p_z"],
                "p_x": record["p_x"],
                "fidelity_lower_bound": record["fidelity_lower_bound"],
                "standard_error": record["standard_error"],
                "circuit_depth": setting["circuit_depth"],
                "two_qubit_gate_count": setting["two_qubit_gate_count"],
                "swap_operations": setting["swap_operations"],
            })


def run_ghz_experiment(
    backend: Any,
    *,
    n_qubits: int = 5,
    independent_runs: int = 10,
    shots: int = 1024,
    physical_qubits: Sequence[int | str] | None = None,
    experiment_id: str | None = None,
    output_root: str | Path | None = None,
    execute: bool = False,
) -> list[dict[str, Any]]:
    """Run one Z/X batch per independent job, only when ``execute=True``.

    Each finished job is saved before the next submission. If a submission or
    result fails, a status record is saved and execution stops. Raw counts are
    never filtered, mitigated, or replaced. Experiment IDs cannot be reused,
    preventing an earlier run from being overwritten.
    """
    experiment_plan(n_qubits, independent_runs, shots)
    if not execute:
        raise RuntimeError("QPU execution is disabled; set execute=True after approval")

    origin = _origin(backend)
    if experiment_id is None:
        experiment_id = f"ghz{n_qubits}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", experiment_id):
        raise ValueError("experiment_id must use letters, digits, underscores, or hyphens")
    if output_root is None:
        output_root = Path("results/raw/ghz" if origin == "hardware" else "results/simulated/ghz")

    circuits = transpile_ghz_measurements(backend, n_qubits, physical_qubits)
    metrics = {basis: circuit_metrics(circuit, backend, n_qubits) for basis, circuit in circuits.items()}
    directory = Path(output_root) / experiment_id
    directory.mkdir(parents=True, exist_ok=False)
    records: list[dict[str, Any]] = []

    run_options: dict[str, Any] = {"shots": shots}
    if origin == "hardware":
        # Explicitly disable IQM heralding: no shots may be post-selected.
        from iqm.iqm_client import CircuitCompilationOptions, HeraldingMode

        run_options["circuit_compilation_options"] = CircuitCompilationOptions(
            heralding_mode=HeraldingMode.NONE
        )

    for run_id in range(1, independent_runs + 1):
        record: dict[str, Any] = {
            "experiment_id": experiment_id,
            "run_id": run_id,
            "data_origin": origin,
            "status": "pending",
            "hardware_backend": backend.name,
            "job_ids": [],
            "timestamp_utc": _timestamp(),
            "n_qubits": n_qubits,
            "physical_qubit_mapping": metrics["Z"]["physical_mapping"],
            "p_z": None,
            "p_x": None,
            "fidelity_lower_bound": None,
            "standard_error": None,
            "settings": {
                basis: {
                    "measurement_basis": basis,
                    "requested_shots": shots,
                    "returned_shots": None,
                    "raw_counts": {},
                    "circuit_depth": metrics[basis]["depth"],
                    "two_qubit_gate_count": metrics[basis]["two_qubit_gate_count"],
                    "swap_operations": metrics[basis]["swap_operations"],
                }
                for basis in ("Z", "X")
            },
        }
        try:
            job = backend.run([circuits["Z"], circuits["X"]], **run_options)
            record["job_ids"] = [str(job.job_id())]
        except Exception as exc:
            record["status"] = "submission_failed"
            record["error_type"] = type(exc).__name__
            record["timestamp_utc"] = _timestamp()
            _save_record(record, directory)
            raise RuntimeError(f"run {run_id} submission failed; status saved") from None

        try:
            result = job.result()
            for index, basis in enumerate(("Z", "X")):
                counts = dict(result.get_counts(index))
                record["settings"][basis]["raw_counts"] = counts
                record["settings"][basis]["returned_shots"] = sum(counts.values())
            estimate = estimate_witness(
                record["settings"]["Z"]["raw_counts"],
                record["settings"]["X"]["raw_counts"],
                n_qubits,
            )
            record["p_z"] = estimate.p_z
            record["p_x"] = estimate.p_x
            record["fidelity_lower_bound"] = estimate.fidelity_lower_bound
            record["standard_error"] = estimate.standard_error
            record["status"] = (
                "completed" if estimate.shots_z == shots and estimate.shots_x == shots
                else "shot_mismatch"
            )
        except Exception as exc:
            record["status"] = "result_failed"
            record["error_type"] = type(exc).__name__

        record["timestamp_utc"] = _timestamp()
        _save_record(record, directory)
        records.append(record)
        if record["status"] != "completed":
            raise RuntimeError(f"run {run_id} returned status {record['status']}; raw data saved")

    return records
