"""Read-only reconstruction of archived LAGRANGE submitted-circuit hashes."""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
from pathlib import Path

from src.ghz_lagrange import connect_lagrange

ROOT = Path(__file__).resolve().parents[1]
PILOT = "ghz5_lagrange_pilot_20261212T142406Z_0117c4a2"
FOLLOWUP = "ghz5_lagrange_followup_20261212T143834Z_ad2d80a0"
OUTPUT = ROOT / "results/processed/ghz/lagrange_pilot_hash_audit"


def _digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def audit(token_file: Path) -> dict:
    """Retrieve existing job payloads only; never call backend.run."""
    backend = connect_lagrange(token_file)
    jobs = [(PILOT, 1)] + [(FOLLOWUP, i) for i in range(1, 10)]
    records = []
    for experiment_id, run_id in jobs:
        directory = ROOT / "results/raw/ghz" / experiment_id
        archived = json.loads((directory / f"run_{run_id:03d}.json").read_text())
        sidecar = json.loads((directory / f"run_{run_id:03d}_calibration.json").read_text())
        job_id = archived["job_ids"][0]
        if sidecar["job_id"] != job_id:
            raise ValueError(f"Archived job ID mismatch for {experiment_id} run {run_id}")
        tracker = backend.retrieve_job(job_id)._job_tracker
        payload = tracker.payload()
        circuit_data = [dataclasses.asdict(circuit) for circuit in payload.circuits]
        digest = _digest(circuit_data)
        saved = sidecar.get("native_circuit_sha256")
        if saved is not None and digest != saved:
            raise ValueError(f"Recorded hash differs from retrieved payload for {job_id}")
        if str(payload.calibration_set_id) != sidecar["calibration_set_id"]:
            raise ValueError(f"Calibration differs from archived sidecar for {job_id}")
        if payload.shots != sidecar["job_parameters"]["shots"]:
            raise ValueError(f"Shot count differs from archived sidecar for {job_id}")
        records.append({
            "experiment_id": experiment_id, "run_id": run_id, "job_id": job_id,
            "job_status": str(tracker.status), "calibration_set_id": str(payload.calibration_set_id),
            "shots_per_circuit": payload.shots, "qubit_mapping": payload.qubit_mapping,
            "circuit_names": [item["name"] for item in circuit_data],
            "instruction_counts": [len(item["instructions"]) for item in circuit_data],
            "reconstructed_native_circuit_sha256": digest,
            "archived_native_circuit_sha256": saved,
            "circuits": circuit_data,
        })
    pilot = records[0]
    return {
        "data_origin": "read_only_provider_retrieval_of_existing_jobs",
        "qpu_jobs_submitted": 0,
        "hash_method": "sha256(json.dumps([dataclasses.asdict(c) for c in payload.circuits], sort_keys=True, separators=(',', ':')).encode())",
        "pilot_hash_was_archived": pilot["archived_native_circuit_sha256"] is not None,
        "pilot_matches_every_followup_payload": all(
            record["circuits"] == pilot["circuits"] for record in records[1:]),
        "all_reconstructed_hashes_equal": len({record["reconstructed_native_circuit_sha256"]
                                               for record in records}) == 1,
        "all_recorded_followup_hashes_verified": all(
            record["archived_native_circuit_sha256"] == record["reconstructed_native_circuit_sha256"]
            for record in records[1:]),
        "jobs": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--token-file", required=True, type=Path,
                        help="Path to existing external token file; contents are never printed or saved")
    parser.add_argument("--output", type=Path,
                        default=OUTPUT / "retrieved_job_circuits.json",
                        help="New derived audit file; existing files are never overwritten")
    args = parser.parse_args()
    report = audit(args.token_file)
    target = args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(json.dumps({key: value for key, value in report.items() if key != "jobs"}, indent=2))
    print("pilot_reconstructed_sha256", report["jobs"][0]["reconstructed_native_circuit_sha256"])


if __name__ == "__main__":
    main()
