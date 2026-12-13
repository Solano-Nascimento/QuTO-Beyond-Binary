"""One matched Emerald 20/21 pilot. Offline by default. Never retry a submission."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
from getpass import getpass, GetPassWarning
import hashlib
import json
import sys
import warnings

from qiskit import qpy

from src.cluster_confirm import ROOT, SHOTS, protocol, read
from src.cluster_packing import evaluate
from src.cluster_pilot import prepare
from src.cluster_two import estimate
from src.emerald_metrics import CAL, job_metadata, review_job

DEST = ROOT / "results/raw/cluster_batches/emerald20_21_v1"


def layouts():
    ref = protocol()
    path = ref["layout"]
    if ref["snapshot"] != str(CAL) or len(path) != 20 or path[0] != "QB24":
        raise ValueError("Unexpected baseline")
    return [path, path[::-1] + ["QB16"]]


def compile_pair(backend):
    circuits, parts = [], []
    for path in layouts():
        pair, part = prepare(backend, path, parallel=True)
        if any(s["depth"] != 5 or s["swap_operations"] for s in part["settings"]):
            raise ValueError("Unexpected routing or depth")
        circuits.extend(pair)
        parts.append(part)
    names = [c.name for c in circuits]
    if len(set(names)) != 4 or SHOTS != 4096:
        raise ValueError("Unexpected batch")
    return circuits, dict(experiments=parts, circuits=names, shots=SHOTS, total_shots=4*SHOTS,
                          snapshot=str(CAL), backend="emerald", role="exploratory pilot",
                          primary="Cluster-21 two-color", secondary="packing GME score",
                          control="Cluster-20", readout_mitigation=False)


def score(raw, plan):
    paths = layouts()
    if (not raw["success"] or raw["names"] != plan["circuits"]
            or raw["calibration_ids"] != [str(CAL)]*4 or len(raw["counts"]) != 4
            or [e["layout"] for e in plan["experiments"]] != paths
            or any(sum(h.values()) != SHOTS for h in raw["counts"])):
        raise ValueError("Check returned execution metadata and counts")
    rows = {}
    for i, path in enumerate(paths):
        pair = raw["counts"][2*i:2*i+2]
        n = len(path)
        rows[str(n)] = dict(two_color=asdict(estimate(*pair, n)),
                            packing=asdict(evaluate(*pair, n)))
    return rows


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)


def check_current(backend):
    current = backend.client.get_dynamic_quantum_architecture(None).calibration_set_id
    print("Device", backend.name, "current calibration", current, flush=True)
    if backend.name != "emerald" or current != CAL:
        raise ValueError("Emerald calibration changed")


def dispatch(backend, folder, *, approved=False):
    if not approved or folder.exists():
        raise RuntimeError("Submission disabled or pilot already started")
    check_current(backend)
    circuits, plan = compile_pair(backend)
    definition = backend.create_circuit_job_definition(circuits, shots=SHOTS)
    if (str(definition.calibration_set_id) != str(CAL)
            or [c.name for c in definition.circuits] != plan["circuits"]
            or review_job(job_metadata(definition, layouts()))):
        raise ValueError("Unexpected IQM job definition")
    check_current(backend)
    folder.mkdir(exist_ok=False)
    with (folder/"circuits.qpy").open("xb") as f:
        qpy.dump(circuits, f)
    plan.update(qpy_sha256=hashlib.sha256((folder/"circuits.qpy").read_bytes()).hexdigest(),
                created_utc=datetime.now(timezone.utc).isoformat())
    save(folder/"plan.json", plan)
    save(folder/"submitted_circuits.json", [asdict(c) for c in definition.circuits])
    tracker = backend.client.submit_circuit_job(definition)
    uid = str(tracker.job_id)
    print("Job ID", uid, flush=True)
    save(folder/"job.json", {"job_id": uid})
    from iqm.qiskit_iqm.iqm_job import IQMJob
    return IQMJob(backend, tracker)


def collect(job, folder):
    print("Waiting for Emerald. Keep this window open.", flush=True)
    result = job.result(timeout=7200, cancel_after_timeout=False)
    uid = read(folder/"job.json")["job_id"]
    if str(result.job_id) != uid or not result.success:
        raise ValueError("Job incomplete or identifier mismatch")
    raw = dict(job_id=uid, success=result.success, counts=result.get_counts(),
               names=[item.header["name"] for item in result.results],
               calibration_ids=[str(item.calibration_set_id) for item in result.results],
               collected_utc=datetime.now(timezone.utc).isoformat())
    save(folder/"raw.json", raw)
    return analyze(folder)


def analyze(folder):
    raw = read(folder/"raw.json")
    if raw["job_id"] != read(folder/"job.json")["job_id"]:
        raise ValueError("Job mismatch")
    rows = score(raw, read(folder/"plan.json"))
    if not (folder/"estimate.json").exists():
        save(folder/"estimate.json", rows)
    for n, methods in rows.items():
        for label, row in methods.items():
            print(f"Cluster-{n} {label}: {row['score']:.6f}  lower95={row['lower95']:.6f}")
    print("Exploratory only. All shots retained.", folder)
    return rows


def connect():
    from iqm.qiskit_iqm import IQMProvider
    if not sys.stdin.isatty():
        raise RuntimeError("Use an interactive terminal")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        token = getpass("IQM Resonance token (hidden, blank cancels): ").strip()
    if not token:
        raise SystemExit("Cancelled.")
    provider = IQMProvider("https://resonance.iqm.tech", quantum_computer="emerald", token=token)
    return provider.get_backend(calibration_set_id=CAL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Check live Emerald compilation")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit-one", action="store_true", help="Authorize one 16,384-shot pilot")
    mode.add_argument("--collect", action="store_true", help="Only retrieve the existing job")
    args = parser.parse_args()
    if args.submit_one and not args.live:
        parser.error("--submit-one requires --live")
    if not args.live and not args.collect:
        from iqm.qiskit_iqm import IQMFakeAphrodite
        _, plan = compile_pair(IQMFakeAphrodite())
        print("Offline only. No job submitted.", json.dumps(plan, indent=2))
        return
    if (DEST/"raw.json").is_file():
        analyze(DEST)
        return
    if not args.submit_one and not args.collect:
        backend = connect()
        check_current(backend)
        print(json.dumps(compile_pair(backend)[1], indent=2))
        return
    if DEST.exists() or args.collect:
        if not (DEST/"job.json").is_file():
            raise SystemExit("No recorded ID. Check Resonance for any pending job. No submission.")
        uid = read(DEST/"job.json")["job_id"]
        print("Collection only. No new submission.", uid)
        job = connect().retrieve_job(uid)
    else:
        print("QuTO | Emerald: ONE paid pilot, Cluster-20 + Cluster-21 via QB16.")
        print("4 circuits x 4096 = 16384 shots. No automatic retries.")
        print("Check project, price, balance and no duplicate in Resonance.")
        backend = connect()
        check_current(backend)
        if input("Type SUBMIT EMERALD to spend credits: ") != "SUBMIT EMERALD":
            print("Cancelled.")
            return
        job = dispatch(backend, DEST, approved=True)
    collect(job, DEST)


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        print("Stopped:", type(exc).__name__)
        if DEST.exists():
            print("Check the existing job. Use --collect only. No automatic retry.")
        else:
            print("No submission. Check authentication, calibration and connectivity.")
        if sys.stdin.isatty():
            input("Press Enter to close.")
        sys.exit(1)
