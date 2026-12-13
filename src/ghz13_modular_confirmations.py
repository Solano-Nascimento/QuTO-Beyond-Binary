"""One-at-a-time GHZ-13 modular follow-ups; never submits on import.

Use only after independently ruling out confirmations submitted outside this
workspace. Each call makes at most one matched repetition (two QPU jobs).
"""

from __future__ import annotations

import json

from src.ghz13_modular_handoff import ORDER, ROOT, check_against_frozen
from src.ghz13_modular_pilot import finalize, stage, submit_batch

RAW = ROOT / "results/raw/ghz"
PILOT = RAW / "ghz13_garnet_modular_pilot_20261212T184411Z_01bdf957"
FROZEN = ROOT / "results/simulated/ghz/modular_witness_handoff/ghz13_modular_handoff.json"


def run_one(backend, *, expected_existing_followups: int,
            external_jobs_ruled_out: bool = False) -> dict:
    """Submit exactly one new matched run; stop on any incomplete prior run."""
    if external_jobs_ruled_out is not True:
        raise ValueError("External confirmation jobs have not been ruled out")
    if type(expected_existing_followups) is not int or not 0 <= expected_existing_followups < 9:
        raise ValueError("Expected follow-up count must be 0 through 8")
    existing = sorted(RAW.glob("ghz13_garnet_modular_followup_*"))
    if len(existing) != expected_existing_followups:
        raise ValueError("Follow-up count changed; investigate before any new job")
    if len(existing) >= 9:
        raise ValueError("Nine follow-ups already exist; no more jobs allowed")
    if any(not (directory / "summary.json").exists() for directory in existing):
        raise ValueError("An earlier follow-up is incomplete; investigate before any new job")
    if sum(len(list(directory.glob("batch_*_job_id.json"))) for directory in existing) != 2 * len(existing):
        raise ValueError("Earlier follow-up job count is inconsistent")
    frozen = json.loads(FROZEN.read_text())
    circuits, manifest = check_against_frozen(backend, frozen)
    pilot = json.loads((PILOT / "preflight.json").read_text())
    if (manifest["ordered_settings"] != list(ORDER) or
            manifest["physical_mapping_logical_order"] != pilot["physical_mapping_logical_order"] or
            manifest["submission_batches"] != pilot["submission_batches"] or
            manifest["topology"] != "tree" or manifest["n_qubits"] != 13 or
            manifest["k"] != 13 or manifest["total_requested_shots"] != 8192):
        raise ValueError("Confirmation layout or protocol differs from pilot")
    if ({item["setting"]: item["native_circuit_sha256"] for item in manifest["settings"]}
            != {item["setting"]: item["native_circuit_sha256"] for item in pilot["settings"]}):
        raise ValueError("Confirmation circuit fingerprints differ from pilot")
    if str(backend._calibration_set_id) != pilot["calibration_set_id"]:
        raise ValueError("Garnet calibration differs from the original pilot")
    directory = stage(backend, circuits, manifest, label="followup")
    submit_batch(backend, circuits, directory, 0)
    submit_batch(backend, circuits, directory, 1)
    return finalize(directory)
