"""One-off GHZ-13 modular pilot persistence; never submits on import.

Call stage(), then submit_batch(..., 0), then submit_batch(..., 1), then
finalize() separately in the authenticated Garnet kernel. Existing intent
files prevent automatic or accidental resubmission.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from typing import Any
from uuid import uuid4

from qiskit import qpy

from src.ghz13_modular_handoff import ORDER, ROOT, SHOTS, unequal_shot_batches
from src.ghz_bekzhan_witness import native_circuit_fingerprint
from src.ghz_filter import estimate


def _write_new(path: Path, value: Any) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, default=str)
        handle.write("\n")


def _current_calibration(backend: Any) -> str:
    pinned = backend._calibration_set_id
    current = backend.client.get_dynamic_quantum_architecture()
    if backend.name != "garnet" or current.calibration_set_id != pinned:
        raise ValueError("Garnet backend calibration is no longer current")
    return str(pinned)


def stage(backend: Any, circuits: dict, manifest: dict, *, label: str = "pilot") -> Path:
    """Persist validated live circuits and calibration before either job."""
    if label not in ("pilot", "followup"):
        raise ValueError("Unsupported GHZ-13 run label")
    calibration_id = _current_calibration(backend)
    if not manifest.get("canonical_prefix_equivalent_to_frozen"):
        raise ValueError("Frozen native preparation prefix was not verified")
    batches = unequal_shot_batches(circuits, manifest)
    if [(len(items), shots) for items, shots in batches] != [(1, 2732), (13, 420)]:
        raise ValueError("Incorrect fixed shot batches")
    for entry in manifest["settings"]:
        name = entry["setting"]
        if native_circuit_fingerprint(circuits[name], backend, 13) != entry["native_circuit_sha256"]:
            raise ValueError(f"Circuit {name} changed after validation")
    calibration = backend.client.get_calibration_set(backend._calibration_set_id)
    metrics = backend.client.get_quality_metric_set(backend._calibration_set_id)
    selected = set(manifest["physical_mapping_logical_order"])
    selected_edges = {frozenset(edge) for edge in manifest["tree_edges_physical"]}
    selected_metrics = []
    for item in metrics.observations:
        value = item.value
        if not (isinstance(value, (int, float)) and not isinstance(value, bool)
                and isfinite(float(value))):
            continue
        field = str(item.dut_field)
        qubits = set(re.findall(r"QB\d+", field))
        if (len(qubits) == 1 and qubits <= selected or
                len(qubits) == 2 and frozenset(qubits) in selected_edges):
            selected_metrics.append({"metric": field, "value": float(value),
                                     "unit": str(item.unit)})
    if not selected_metrics:
        raise ValueError("Selected-qubit calibration metrics are unavailable")
    experiment_id = f"ghz13_garnet_modular_{label}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}_{uuid4().hex[:8]}"
    directory = ROOT / "results/raw/ghz" / experiment_id
    directory.mkdir(parents=True, exist_ok=False)
    with (directory / "submitted_circuits.qpy").open("xb") as handle:
        qpy.dump([circuits[name] for name in ORDER], handle)
    manifest = dict(manifest)
    manifest.update({"data_origin": "live_pre_submission_preflight", "experiment_id": experiment_id,
                     "calibration_set_id": calibration_id,
                     "submitted_circuits_qpy_sha256": hashlib.sha256(
                         (directory / "submitted_circuits.qpy").read_bytes()).hexdigest()})
    _write_new(directory / "preflight.json", manifest)
    _write_new(directory / "calibration.json", {
        "backend": backend.name, "calibration_set_id": calibration_id,
        "created_timestamp": str(calibration.created_timestamp),
        "end_timestamp": str(calibration.end_timestamp),
        "calibration_observations": len(calibration.observations),
        "quality_observations": len(metrics.observations),
        "selected_quality_metrics": selected_metrics,
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
    })
    return directory


def submit_batch(backend: Any, circuits: dict, directory: Path, batch_index: int) -> str:
    """Submit one fixed batch once, save its ID immediately, then retain counts."""
    if batch_index not in (0, 1):
        raise ValueError("Only the two fixed batches are allowed")
    preflight = json.loads((directory / "preflight.json").read_text())
    if _current_calibration(backend) != preflight["calibration_set_id"]:
        raise ValueError("Calibration changed after preflight")
    if batch_index == 1 and not (directory / "batch_0_completed.json").exists():
        raise ValueError("Z batch has not completed successfully")
    batches = unequal_shot_batches(circuits, preflight)
    names = preflight["submission_batches"][batch_index]["settings"]
    submitted, shots = batches[batch_index]
    for name in names:
        expected = next(item for item in preflight["settings"] if item["setting"] == name)
        if native_circuit_fingerprint(circuits[name], backend, 13) != expected["native_circuit_sha256"]:
            raise ValueError(f"Circuit {name} changed after preflight")
    _write_new(directory / f"batch_{batch_index}_intent.json", {
        "settings": names, "shots_per_circuit": shots,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    })
    from iqm.iqm_client import CircuitCompilationOptions, HeraldingMode

    try:
        job = backend.run(list(submitted), shots=shots,
                          circuit_compilation_options=CircuitCompilationOptions(
                              heralding_mode=HeraldingMode.NONE))
    except Exception as exc:
        _write_new(directory / f"batch_{batch_index}_submission_failed.json", {
            "error_type": type(exc).__name__, "error": str(exc)})
        raise
    job_id = str(job.job_id())
    _write_new(directory / f"batch_{batch_index}_job_id.json", {
        "job_id": job_id, "settings": names, "shots_per_circuit": shots,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    })
    try:
        result = job.result()
        returned = {}
        for index, name in enumerate(names):
            counts = {str(key): int(value) for key, value in result.get_counts(index).items()}
            _write_new(directory / f"{name}_counts.json", {
                "job_id": job_id, "setting": name, "requested_shots": shots,
                "returned_shots": sum(counts.values()), "raw_counts": counts,
            })
            returned[name] = sum(counts.values())
        tracker = job._job_tracker
        payload = tracker.payload()
        timeline = [{"status": item.status, "source": item.source,
                     "timestamp": str(item.timestamp)} for item in tracker.job_data.timeline]
        starts = [item.timestamp for item in tracker.job_data.timeline
                  if item.status == "execution_started"]
        ends = [item.timestamp for item in tracker.job_data.timeline
                if item.status == "execution_ended"]
        qpu_seconds = ((ends[0] - starts[0]).total_seconds() if starts and ends else None)
        credits = {key: value for key, value in vars(tracker.job_data).items()
                   if "credit" in key.lower() or "cost" in key.lower()}
        completed = {
            "job_id": job_id, "status": str(tracker.status), "settings": names,
            "requested_shots_per_circuit": shots, "returned_shots": returned,
            "result_calibration_set_id": str(payload.calibration_set_id),
            "heralding_mode": str(payload.heralding_mode),
            "qpu_execution_seconds": qpu_seconds, "credits_if_available": credits,
            "timeline": timeline,
        }
        if (any(value != shots for value in returned.values()) or
                str(payload.calibration_set_id) != preflight["calibration_set_id"]):
            _write_new(directory / f"batch_{batch_index}_invalid.json", completed)
            raise ValueError("Returned shots or job calibration differ from preflight")
        _write_new(directory / f"batch_{batch_index}_completed.json", completed)
        return job_id
    except Exception as exc:
        _write_new(directory / f"batch_{batch_index}_collection_failed.json", {
            "job_id": job_id, "error_type": type(exc).__name__, "error": str(exc)})
        raise


def finalize(directory: Path) -> dict:
    """Estimate once from the complete new matched run; no backend access."""
    preflight = json.loads((directory / "preflight.json").read_text())
    batches = [json.loads((directory / f"batch_{index}_completed.json").read_text())
               for index in (0, 1)]
    counts = []
    for name in ORDER:
        record = json.loads((directory / f"{name}_counts.json").read_text())
        if record["setting"] != name or record["returned_shots"] != SHOTS[name]:
            raise ValueError(f"Incomplete matched counts for {name}")
        counts.append(record["raw_counts"])
    witness = estimate(counts, 13, 13, alpha=0.05, logical_to_classical=range(13))
    if tuple(witness.shots) != tuple(SHOTS[name] for name in ORDER):
        raise ValueError("Estimator shot allocation differs from frozen protocol")
    summary = {
        "experiment_id": preflight["experiment_id"], "data_origin": "hardware",
        "job_ids": [batch["job_id"] for batch in batches], "n_qubits": 13,
        "topology": "tree", "k": 13, "shots": dict(SHOTS),
        "total_returned_shots": sum(witness.shots), "p_z": witness.p_z,
        "coherence_filter": witness.coherence_filter, "residue_correction_d": witness.residue,
        "modular_witness_score": witness.score,
        "one_sided_95pct_penalty": witness.penalty,
        "one_sided_95pct_lower": witness.lower,
        "certified_genuine_13_qubit_entanglement": witness.lower > 0.5,
        "qpu_execution_seconds": sum(batch["qpu_execution_seconds"] for batch in batches
                                     if batch["qpu_execution_seconds"] is not None),
        "credits_if_available": [batch["credits_if_available"] for batch in batches],
        "calibration_set_id": preflight["calibration_set_id"],
        "circuit_fingerprints": {item["setting"]: item["native_circuit_sha256"]
                                 for item in preflight["settings"]},
    }
    _write_new(directory / "summary.json", summary)
    return summary
