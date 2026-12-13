"""Compare archived SSRO definitions and optionally read historical Emerald metadata."""
import argparse
import csv
from getpass import getpass, GetPassWarning
import json
from math import isfinite, log
from pathlib import Path
import sys
from uuid import UUID
import warnings

from src.cluster_diagnostics import PILOT, ROOT, SERIES, load_data
from src.cluster_readout import compatibility, scenario

CAL = UUID("b578d9a8-71ee-43aa-84aa-603f88a4775f")
FAMILIES = ("measure.constant", "measure_fidelity.shelved_constant")


def rates(snapshot, qubits, family):
    """Only unconditional rates. Never substitute heralded or missing values."""
    if (snapshot["invalid"] or snapshot["observation_set_type"] != "quality-metric-set"
            or str(snapshot["describes_id"]) != str(CAL)):
        raise ValueError("Invalid or unrelated quality set")
    values = {o["dut_field"]: o["value"] for o in snapshot["observations"] if not o["invalid"]}
    return {q: tuple(values[f"metrics.ssro.{family}.{q}.error_{d}"]
                     for d in ("0_to_1", "1_to_0")) for q in qubits}


def compare(snapshot, paths, pairs):
    for family in FAMILIES:
        for n, path in paths.items():
            mapping = rates(snapshot, path, family)
            channels = [mapping[q] for q in path]
            row = scenario(pairs[n], channels, 0)
            checks = list(compatibility(pairs[n], channels, (0.,)))
            # Two diagnostic tests on 66 supports for each of two families.
            threshold = 2*2*sum(paths)/0.05
            yield dict(family=family, n=n, raw=row["raw"], inverse=row["inverse_score"],
                       inverse_flags=sum(c["log_e"] > log(threshold) for c in checks),
                       direct_flags=sum(c["lower_tail_p"] < 1/threshold for c in checks))


def inspect_history(client, snapshot, qubits):
    """Only read metadata for the archived ID. No fallback to today's calibration."""
    report = {"backend": "emerald", "calibration": str(CAL)}
    try:
        dqa = client.get_dynamic_quantum_architecture(CAL)
        if dqa.calibration_set_id != CAL or not set(qubits) <= set(dqa.qubits):
            raise ValueError("Architecture mismatch")
        report["measurement_defaults"] = {
            name: {q: gate.get_default_implementation((q,)) for q in qubits if (q,) in gate.loci}
            for name, gate in dqa.gates.items() if name.startswith("measure")
        }
    except Exception as exc:
        report["architecture_error"] = type(exc).__name__
    try:
        metrics = client.get_quality_metric_set(CAL)
        if metrics.describes_id != CAL or metrics.invalid:
            raise ValueError("Quality snapshot mismatch")
        current = dict(describes_id=metrics.describes_id, invalid=metrics.invalid,
                       observation_set_type=metrics.observation_set_type.value,
                       observations=[dict(dut_field=o.dut_field, value=o.value, invalid=o.invalid)
                                     for o in metrics.observations if o.dut_field.startswith("metrics.ssro.")])
        report["same_quality_set_id"] = str(metrics.observation_set_id) == str(snapshot["observation_set_id"])
        report["max_abs_rate_change"] = {}
        for family in FAMILIES:
            old, new = (rates(source, qubits, family) for source in (snapshot, current))
            report["max_abs_rate_change"][family] = max(
                abs(x-y) for q in qubits for x, y in zip(old[q], new[q]))
    except Exception as exc:
        report["quality_error"] = type(exc).__name__
    return report


def job_metadata(payload, layouts):
    """Summarize submitted operations without saving the provider payload."""
    from iqm.qiskit_iqm.qiskit_to_iqm import MeasurementKey
    expected = [path for path in layouts for _ in range(2)]
    if len(payload.circuits) != len(expected):
        raise ValueError("Unexpected circuit count")
    mapping = payload.qubit_mapping or {}
    circuits = []
    for circuit, path in zip(payload.circuits, expected):
        ops = [op for op in circuit.instructions if op.name.startswith("measure")]
        wires = {}
        for op in ops:
            key = MeasurementKey.from_string(op.args["key"])
            locus = op.locus if hasattr(op, "locus") else op.qubits
            if len(locus) != 1 or key.creg_len != len(path) or key.creg_idx != 0:
                raise ValueError("Unexpected register or locus")
            wires[key.clbit_idx] = mapping.get(locus[0], locus[0])
        circuits.append(dict(n=len(path), operations=sorted({op.name for op in ops}),
                             implementations=sorted({op.implementation or "default" for op in ops}),
                             wiring_matches=len(ops) == len(path) and wires == dict(enumerate(path))))
    return dict(shots=payload.shots, heralding=payload.heralding_mode.value,
                requested_calibration=str(payload.calibration_set_id or "default"), circuits=circuits)


def pulse_metadata(client, paths):
    """Keep scalar timing and discrimination fields on relevant sites and edges."""
    data = client.get_calibration_set(CAL)
    if data.observation_set_id != CAL or data.invalid:
        raise ValueError("Invalid pulse calibration")
    sites = set().union(*paths.values())
    edges = {frozenset(pair) for path in paths.values() for pair in zip(path, path[1:])}
    filtered = {}
    for obs in data.observations:
        fields = obs.dut_field.split(".")
        if obs.invalid or len(fields) != 5 or fields[0] != "gates":
            continue
        _, gate, _, locus, metric = fields
        if gate == "cz":
            if frozenset(locus.split("__")) not in edges:
                continue
        elif gate not in {"measure", "measure_fidelity", "prx"} or locus not in sites:
            continue
        if (metric in {"duration", "integration_length", "integration_threshold"}
                and type(obs.value) in (float, int) and isfinite(obs.value)):
            filtered[obs.dut_field] = {"value": obs.value, "unit": obs.unit}
    return filtered


def inspect_jobs(client, paths, *, include_pulses=True):
    """Read only the eleven job payloads referenced by the diagnostic study."""
    folders = [ROOT / "raw" / SERIES / f"run_{i:02}" for i in range(1, 11)] + [ROOT / "raw" / PILOT]
    jobs = []
    for folder in folders:
        uid = UUID(json.loads((folder / "job.json").read_text())["job_id"])
        layouts = [paths[22], paths[24]] if folder == folders[-1] else [paths[20]]
        stage = "job_lookup"
        try:
            tracker = client.get_job(uid)
            if str(tracker.job_id) != str(uid):
                raise ValueError("Job ID mismatch")
            stage = "payload_lookup"
            payload = tracker.payload()
            stage = "measurement_decoding"
            info = job_metadata(payload, layouts)
        except Exception as exc:
            info = {"error": type(exc).__name__, "stage": stage}
        jobs.append(dict(job_id=str(uid), **info))
    report = {"backend": "emerald", "calibration": str(CAL), "jobs": jobs}
    if not include_pulses:
        return report
    try:
        report["pulse_fields"] = pulse_metadata(client, paths)
    except Exception as exc:
        report["pulse_error"] = type(exc).__name__
    return report


def review_job(job, *, expected_calibration=CAL):
    """Flag metadata that needs manual review before using the SSRO model."""
    if "error" in job:
        return [job.get("stage", "unknown") + "/" + job["error"]]
    issues = []
    if job["requested_calibration"] not in ("default", str(expected_calibration)):
        issues.append("calibration")
    if job["shots"] != 4096:
        issues.append("shots")
    if job["heralding"] != "none":
        issues.append("heralding")
    for circuit in job["circuits"]:
        if not circuit["wiring_matches"]:
            issues.append("wiring")
        if circuit["operations"] != ["measure"] or not set(circuit["implementations"]) <= {"default", "constant"}:
            issues.append("measurement")
    return sorted(set(issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=ROOT.parent / "calibration_data" /
                        "calibration-data-2026-12-12T05_15_42.060875Z.json")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inspect-history", action="store_true", help="Read historical metadata only")
    mode.add_argument("--inspect-jobs", action="store_true", help="Read prior job settings and historical pulse metadata")
    mode.add_argument("--original-project", action="store_true",
                      help="Read the eleven jobs with the original project token and save a separate report")
    args = parser.parse_args()
    if args.original_project:
        args.inspect_jobs = True
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    paths, pairs = load_data(str(CAL))
    qubits = sorted(set().union(*paths.values()))
    if not (args.inspect_history or args.inspect_jobs):
        rows = list(compare(snapshot, paths, pairs))
        out = ROOT / "processed" / "cluster_diagnostics" / "ssro_families.csv"
        out.parent.mkdir(exist_ok=True, parents=True)
        with out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(out)
        return
    if not sys.stdin.isatty():
        parser.error("Use an interactive terminal for the hidden prompt.")
    from iqm.iqm_client import IQMClient
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        token = getpass("IQM Resonance token (hidden, metadata only): ").strip()
    if not token:
        parser.error("Empty token")
    try:
        client = IQMClient.from_url("https://resonance.iqm.tech", quantum_computer="emerald", token=token)
    except Exception as exc:
        parser.error(f"Could not initialize IQMClient ({type(exc).__name__})")
    try:
        if args.inspect_jobs:
            report = inspect_jobs(client, paths, include_pulses=not args.original_project)
        else:
            report = inspect_history(client, snapshot, qubits)
    finally:
        client.close()
    if args.inspect_jobs:
        failed = sum("error" in job for job in report["jobs"])
        print(f"Job definitions read: {len(report['jobs'])-failed}/11")
        report["review"] = {j["job_id"]: review_job(j) for j in report["jobs"]}
        print("Jobs requiring review:", sum(bool(v) for v in report["review"].values()))
        if not args.original_project:
            print("Pulse fields:", len(report.get("pulse_fields", {})))
        if failed:
            print("Job errors:", sorted({j["error"] for j in report["jobs"] if "error" in j}))
        if "pulse_error" in report:
            print("Pulse metadata unavailable:", report["pulse_error"])
    else:
        print(json.dumps(report, indent=2))
    if "measurement_defaults" not in report and "quality_error" in report:
        parser.error("Neither metadata request succeeded. Verify organization access.")
    if args.inspect_jobs and not args.original_project and failed == 11 and not report.get("pulse_fields"):
        parser.error("No metadata retrieved. Check access to the original project.")
    filename = "emerald_jobs_local.json" if args.inspect_jobs else "emerald_history_local.json"
    out = ROOT.parent / "calibration_data" / filename
    if args.original_project:
        from datetime import datetime, timezone
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out = out.with_name(f"emerald_original_{stamp}_local.json")
    with out.open("x" if args.original_project else "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(out)
    if args.original_project and failed == 11:
        parser.error("No job definitions available. Keep the report and check the original project dashboard.")


if __name__ == "__main__":
    main()
