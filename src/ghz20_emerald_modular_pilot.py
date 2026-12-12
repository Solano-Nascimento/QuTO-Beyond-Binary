"""Frozen GHZ-20 Emerald pilot. Call stage, submit_batch(0/1), finalize separately.

Each submission writes an intent file first and never retries automatically.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from uuid import uuid4

from qiskit import qpy

from src.ghz13_modular_handoff import ROOT, _canonical_prefix, _preparation_prefix
from src.ghz13_modular_pilot import _write_new
from src.ghz_bekzhan_witness import native_circuit_fingerprint
from src.ghz_filter import estimate, plan
from src.ghz_lagrange import circuit_metrics

REFERENCE_DIR = ROOT / "results/processed/ghz/emerald_modular_preflight"
ORDER = ("Z",) + tuple(f"E{j}" for j in range(20))
SHOTS = {"Z": 2732, **{f"E{j}": 273 for j in range(20)}}


def _calibration_id(backend):
    if backend.name != "emerald":
        raise ValueError("Expected IQM Emerald")
    current = backend.client.get_dynamic_quantum_architecture().calibration_set_id
    if current != backend._calibration_set_id:
        raise ValueError("Emerald backend calibration is no longer current")
    return str(current)


def _reference():
    report = json.loads((REFERENCE_DIR / "emerald_modular_preflight.json").read_text())
    return report, report["sizes"]["20"]


def _validate(backend, circuits, report, reference):
    if (_calibration_id(backend) != report["calibration_set_id"] or
            len(circuits) != 21 or sum(SHOTS.values()) != 8192 or
            reference["shot_allocation"]["z_shots"] != SHOTS["Z"] or
            reference["shot_allocation"]["shots_per_equatorial_setting"] != SHOTS["E0"]):
        raise ValueError("Frozen Emerald protocol or calibration differs")
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    mapping = reference["physical_mapping_logical_order"]
    by_name = {name: index for index, name in enumerate(names)}
    if not set(mapping) <= by_name.keys():
        raise ValueError("A selected physical qubit is unavailable")
    group = [by_name[name] for name in mapping]
    edges = {frozenset(by_name[name] for name in edge)
             for edge in reference["tree_edges_physical"]}
    if len(edges) != 19 or not edges <= {
        frozenset(edge) for edge in backend.coupling_map.get_edges()
    }:
        raise ValueError("A frozen CZ coupling is unavailable")
    weights, settings = plan(20, 20)
    if weights != (1,) * 20:
        raise ValueError("Modular witness settings changed")
    prefix = _canonical_prefix(_preparation_prefix(circuits[0]))
    if sum(item["name"] == "cz" for item in prefix) != 19:
        raise ValueError("Preparation prefix has the wrong CZ count")
    audit = []
    for circuit, expected, setting in zip(circuits, reference["settings"], settings, strict=True):
        metrics = circuit_metrics(circuit, backend, 20)
        two_qubit = [item for item in circuit.data if len(item.qubits) == 2]
        actual_edges = {frozenset(circuit.find_bit(q).index for q in item.qubits)
                        for item in two_qubit}
        measurement = sorted((circuit.find_bit(item.qubits[0]).index,
                              circuit.find_bit(item.clbits[0]).index)
                             for item in circuit.data if item.operation.name == "measure")
        fingerprint = native_circuit_fingerprint(circuit, backend, 20)
        if (circuit.name != setting.name or expected["name"] != setting.name or
                circuit.num_clbits != 20 or circuit.metadata.get("basis") != setting.name or
                tuple(circuit.metadata.get("angles", ())) != setting.angles or
                circuit.metadata.get("sign") != setting.sign or
                _canonical_prefix(_preparation_prefix(circuit)) != prefix or
                len(two_qubit) != 19 or any(item.operation.name != "cz" for item in two_qubit) or
                actual_edges != edges or metrics["depth"] != (16 if setting.name == "Z" else 17) or
                metrics["swap_operations"] != 0 or
                [x["initial"] for x in metrics["physical_mapping"]] != mapping or
                [x["final"] for x in metrics["physical_mapping"]] != mapping or
                measurement != sorted(zip(group, range(20))) or
                fingerprint != expected["fingerprint_sha256"]):
            raise ValueError(f"Frozen {setting.name} circuit failed live preflight")
        audit.append({"setting": setting.name, "shots": SHOTS[setting.name],
                      "depth": metrics["depth"], "native_cz": 19,
                      "physical_mapping": mapping, "classical_wiring": measurement,
                      "fingerprint_sha256": fingerprint})
    return audit


def stage(backend) -> tuple[Path, list]:
    report, reference = _reference()
    qpy_file = REFERENCE_DIR / reference["qpy_file"]
    if hashlib.sha256(qpy_file.read_bytes()).hexdigest() != reference["qpy_sha256"]:
        raise ValueError("Frozen QPY hash changed")
    with qpy_file.open("rb") as handle:
        circuits = qpy.load(handle)
    audit = _validate(backend, circuits, report, reference)
    from iqm.iqm_client import CircuitCompilationOptions, HeraldingMode
    options = CircuitCompilationOptions(heralding_mode=HeraldingMode.NONE)
    for batch, shots in ((circuits[:1], 2732), (circuits[1:], 273)):
        definition = backend.create_circuit_job_definition(batch, shots=shots,
                                                            circuit_compilation_options=options)
        if len(definition.circuits) != len(batch) or definition.shots != shots:
            raise ValueError("Serialized job definition differs from frozen allocation")
    calibration = backend.client.get_calibration_set(backend._calibration_set_id)
    quality = backend.client.get_quality_metric_set(backend._calibration_set_id)
    selected = set(reference["physical_mapping_logical_order"])
    selected_edges = {frozenset(edge) for edge in reference["tree_edges_physical"]}
    metric_rows = []
    for item in quality.observations:
        value = item.value
        if not (isinstance(value, (int, float)) and not isinstance(value, bool)
                and isfinite(float(value))):
            continue
        qubits = set(re.findall(r"QB\d+", str(item.dut_field)))
        if (len(qubits) == 1 and qubits <= selected or
                len(qubits) == 2 and frozenset(qubits) in selected_edges):
            metric_rows.append({"metric": str(item.dut_field), "value": float(value),
                                "unit": str(item.unit)})
    if not metric_rows:
        raise ValueError("Selected Emerald calibration metrics unavailable")
    directory = ROOT / "results/raw/ghz" / (
        f"ghz20_emerald_modular_pilot_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}_{uuid4().hex[:8]}")
    directory.mkdir(parents=True, exist_ok=False)
    with (directory / "submitted_circuits.qpy").open("xb") as handle:
        qpy.dump(circuits, handle)
    _write_new(directory / "preflight.json", {
        "data_origin": "live_pre_submission_preflight", "experiment_id": directory.name,
        "backend": "emerald", "calibration_set_id": report["calibration_set_id"],
        "physical_mapping_logical_order": reference["physical_mapping_logical_order"],
        "tree_edges_physical": reference["tree_edges_physical"],
        "ordered_settings": list(ORDER), "shots": SHOTS, "total_shots": 8192,
        "n_qubits": 20, "k": 20, "native_cz_per_setting": 19,
        "no_postselection": True, "no_readout_mitigation": True,
        "qpy_sha256": hashlib.sha256((directory / "submitted_circuits.qpy").read_bytes()).hexdigest(),
        "source_qpy_sha256": reference["qpy_sha256"], "circuit_audit": audit,
        "batch_limit_confirmation": "Resonance dashboard maximum circuits per job >=20, user confirmed",
        "budget_confirmation": "User confirmed 8192-shot Emerald pilot budget",
        "mapping_approval": "User confirmed Bekzhan approved frozen mapping",
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
    })
    _write_new(directory / "calibration.json", {
        "calibration_set_id": report["calibration_set_id"],
        "created_timestamp": str(calibration.created_timestamp),
        "end_timestamp": str(calibration.end_timestamp),
        "calibration_observations": len(calibration.observations),
        "quality_observations": len(quality.observations),
        "selected_quality_metrics": metric_rows,
    })
    return directory, circuits


def submit_batch(backend, circuits, directory: Path, index: int) -> str:
    if index not in (0, 1):
        raise ValueError("Only two frozen batches exist")
    preflight = json.loads((directory / "preflight.json").read_text())
    if index == 1 and not (directory / "batch_0_completed.json").exists():
        raise ValueError("Z batch has not completed")
    if _calibration_id(backend) != preflight["calibration_set_id"]:
        raise ValueError("Emerald calibration changed after preflight")
    audit = preflight["circuit_audit"]
    chosen = circuits[:1] if index == 0 else circuits[1:]
    rows = audit[:1] if index == 0 else audit[1:]
    shots = 2732 if index == 0 else 273
    for circuit, row in zip(chosen, rows, strict=True):
        if native_circuit_fingerprint(circuit, backend, 20) != row["fingerprint_sha256"]:
            raise ValueError("Circuit changed after preflight")
    _write_new(directory / f"batch_{index}_intent.json", {
        "settings": [row["setting"] for row in rows], "shots_per_circuit": shots,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    })
    from iqm.iqm_client import CircuitCompilationOptions, HeraldingMode
    try:
        job = backend.run(chosen, shots=shots,
                          circuit_compilation_options=CircuitCompilationOptions(
                              heralding_mode=HeraldingMode.NONE))
    except Exception as exc:
        _write_new(directory / f"batch_{index}_submission_failed.json", {
            "error_type": type(exc).__name__, "error": str(exc)})
        raise
    job_id = str(job.job_id())
    _write_new(directory / f"batch_{index}_job_id.json", {
        "job_id": job_id, "settings": [row["setting"] for row in rows],
        "shots_per_circuit": shots, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    })
    try:
        result = job.result()
        returned = {}
        for offset, row in enumerate(rows):
            name = row["setting"]
            counts = {str(key): int(value) for key, value in result.get_counts(offset).items()}
            returned[name] = sum(counts.values())
            _write_new(directory / f"{name}_counts.json", {
                "job_id": job_id, "setting": name, "requested_shots": shots,
                "returned_shots": returned[name], "raw_counts": counts,
            })
        tracker = job._job_tracker
        payload = tracker.payload()
        timeline = [{"status": item.status, "source": item.source,
                     "timestamp": str(item.timestamp)} for item in tracker.job_data.timeline]
        starts = [item.timestamp for item in tracker.job_data.timeline
                  if item.status == "execution_started"]
        ends = [item.timestamp for item in tracker.job_data.timeline
                if item.status == "execution_ended"]
        completed = {
            "job_id": job_id, "status": str(tracker.status),
            "settings": [row["setting"] for row in rows],
            "requested_shots_per_circuit": shots, "returned_shots": returned,
            "result_calibration_set_id": str(payload.calibration_set_id),
            "heralding_mode": str(payload.heralding_mode),
            "qpu_execution_seconds": (ends[0] - starts[0]).total_seconds() if starts and ends else None,
            "credits_if_available": {key: value for key, value in vars(tracker.job_data).items()
                                     if "credit" in key.lower() or "cost" in key.lower()},
            "timeline": timeline,
        }
        if (any(value != shots for value in returned.values()) or
                completed["result_calibration_set_id"] != preflight["calibration_set_id"]):
            _write_new(directory / f"batch_{index}_invalid.json", completed)
            raise ValueError("Returned shots or calibration differ from preflight")
        _write_new(directory / f"batch_{index}_completed.json", completed)
        return job_id
    except Exception as exc:
        _write_new(directory / f"batch_{index}_collection_failed.json", {
            "job_id": job_id, "error_type": type(exc).__name__, "error": str(exc)})
        raise


def finalize(directory: Path) -> dict:
    preflight = json.loads((directory / "preflight.json").read_text())
    batches = [json.loads((directory / f"batch_{i}_completed.json").read_text())
               for i in (0, 1)]
    counts = []
    for name in ORDER:
        row = json.loads((directory / f"{name}_counts.json").read_text())
        if row["setting"] != name or row["returned_shots"] != SHOTS[name]:
            raise ValueError(f"Incomplete matched counts for {name}")
        counts.append(row["raw_counts"])
    witness = estimate(counts, 20, 20, alpha=0.05, logical_to_classical=range(20))
    if tuple(witness.shots) != tuple(SHOTS[name] for name in ORDER):
        raise ValueError("Estimator shot allocation differs from frozen protocol")
    summary = {
        "data_origin": "hardware", "experiment_id": preflight["experiment_id"],
        "backend": "emerald", "job_ids": [batch["job_id"] for batch in batches],
        "n_qubits": 20, "k": 20, "shots": SHOTS, "total_returned_shots": sum(witness.shots),
        "p_z": witness.p_z, "coherence_filter": witness.coherence_filter,
        "residue_correction_d": witness.residue, "modular_witness_score": witness.score,
        "one_sided_95pct_penalty": witness.penalty,
        "one_sided_95pct_lower": witness.lower,
        "certified_genuine_20_qubit_entanglement": witness.lower > 0.5,
        "qpu_execution_seconds": sum(batch["qpu_execution_seconds"] for batch in batches
                                     if batch["qpu_execution_seconds"] is not None),
        "credits_if_available": [batch["credits_if_available"] for batch in batches],
        "calibration_set_id": preflight["calibration_set_id"],
        "circuit_fingerprints": {row["setting"]: row["fingerprint_sha256"]
                                 for row in preflight["circuit_audit"]},
    }
    _write_new(directory / "summary.json", summary)
    return summary
