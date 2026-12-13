"""One fixed series of ten Cluster-21 jobs. Offline by default."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from statistics import mean
import sys

from qiskit import qpy

from src.cluster_confirm import ROOT, RUNS, SHOTS, read, summarize
from src.cluster_packing import evaluate
from src.cluster_scale_pilot import DEST as PILOT, check_current, connect, layouts, save, score
from src.cluster_two import estimate
from src.emerald_metrics import CAL, job_metadata, review_job

DEST = ROOT / "results/raw/cluster_confirmation/emerald21_v1"


def now():
    return datetime.now(timezone.utc).isoformat()


def frozen():
    pilot = read(PILOT/"plan.json")
    raw = read(PILOT/"raw.json")
    screen = score(raw, pilot)
    qfile = PILOT/"circuits.qpy"
    if (pilot["snapshot"] != str(CAL) or RUNS != 10 or SHOTS != 4096
            or raw["job_id"] != read(PILOT/"job.json")["job_id"]
            or screen["20"]["two_color"]["lower95"] <= .5
            or screen["21"]["two_color"]["score"] <= .5085521
            or hashlib.sha256(qfile.read_bytes()).hexdigest() != pilot["qpy_sha256"]):
        raise ValueError("Check pilot, screening or budget")
    with qfile.open("rb") as f:
        pair = qpy.load(f)[2:]
    plan = dict(**pilot["experiments"][1], backend="emerald", snapshot=str(CAL),
                circuits=pilot["circuits"][2:], runs=RUNS, shots_per_circuit=SHOTS,
                total_shots=2*SHOTS*RUNS, excluded_pilot=raw["job_id"],
                source_qpy_sha256=pilot["qpy_sha256"], source_indices=[2, 3],
                primary="half_credit", secondary="two_color", descriptive="packing",
                rule="1 for no failures, 0.5 for disjoint failed supports, 0 otherwise. "
                     "Sum color means minus 1. Test pooled lower95 > 0.5, then two_color.",
                readout_mitigation=False)
    if [c.name for c in pair] != plan["circuits"] or len(pair) != 2:
        raise ValueError("Wrong circuit order")
    return pair, plan


def validate(definition):
    native = json.loads(json.dumps([asdict(c) for c in definition.circuits]))
    if (native != read(PILOT/"submitted_circuits.json")[2:]
            or str(definition.calibration_set_id) != str(CAL)
            or review_job(job_metadata(definition, [layouts()[1]]))):
        raise ValueError("IQM payload differs from the pilot")
    return native


def analyze(raw, plan, uid):
    counts = raw["counts"]
    if (not raw["success"] or raw["job_id"] != uid or raw["names"] != plan["circuits"]
            or raw["calibration_ids"] != [str(CAL)]*2 or len(counts) != 2
            or any(sum(c.values()) != SHOTS for c in counts)):
        raise ValueError("Unexpected job metadata or shot counts")
    rows = dict(half_credit=asdict(evaluate(*counts, 21, half_credit=True)),
                two_color=asdict(estimate(*counts, 21)), packing=asdict(evaluate(*counts, 21)))
    return json.loads(json.dumps(rows))


def receive(job, run, uid):
    result = job.result(timeout=7200, cancel_after_timeout=False)
    if not result.success or str(result.job_id) != uid:
        raise ValueError("Job incomplete or identifier mismatch")
    save(run/"raw.json", dict(job_id=uid, success=result.success, counts=result.get_counts(),
                              names=[item.header["name"] for item in result.results],
                              calibration_ids=[str(item.calibration_set_id) for item in result.results],
                              collected_utc=now()))


def audit(folder, plan, *, retrieve=None, offline=False):
    if (read(folder/"plan.json") != plan or
            read(folder/"submitted_circuits.json") != read(PILOT/"submitted_circuits.json")[2:]):
        raise ValueError("Series protocol mismatch")
    seen = {plan["excluded_pilot"]}
    rows = []
    for i, run in enumerate(sorted(folder.glob("run_*")), 1):
        if i > RUNS or run.name != f"run_{i:02}" or not (run/"job.json").exists():
            raise RuntimeError("Gap or uncertain dispatch. Check Resonance.")
        uid = read(run/"job.json")["job_id"]
        if not uid or uid in seen:
            raise ValueError("Invalid job ID")
        seen.add(uid)
        if not (run/"raw.json").exists():
            if offline:
                print("Awaiting result for", uid)
                break
            if retrieve is None:
                raise RuntimeError("Use --collect to recover the existing job")
            receive(retrieve(uid), run, uid)
        row = analyze(read(run/"raw.json"), plan, uid)
        if (run/"estimate.json").exists():
            if read(run/"estimate.json") != row:
                raise ValueError("Stored estimate mismatch")
        elif not offline:
            save(run/"estimate.json", row)
        rows.append(row)
    if len(rows) == RUNS:
        summary = {k: summarize([r[k]["score"] for r in rows]) for k in rows[0]}
        if not offline and not (folder/"summary.json").exists():
            save(folder/"summary.json", summary)
        if (folder/"summary.json").exists() and read(folder/"summary.json") != summary:
            raise ValueError("Stored summary mismatch")
        print(json.dumps(summary, indent=2))
    elif offline and rows:
        print(f"Partial results only, {len(rows)}/{RUNS} jobs")
        for key in rows[0]:
            print(key, f"mean={mean(r[key]['score'] for r in rows):.6f}")
    return rows


def execute(backend, folder, *, approved=False, resume=False):
    from iqm.qiskit_iqm.iqm_job import IQMJob
    if not approved or folder.exists() != resume:
        raise RuntimeError("Unauthorized or duplicate start")
    pair, plan = frozen()
    check_current(backend)
    definition = backend.create_circuit_job_definition(pair, shots=SHOTS)
    native = validate(definition)
    if not resume:
        folder.mkdir(exist_ok=False)
        save(folder/"plan.json", plan)
        save(folder/"submitted_circuits.json", native)
    rows = audit(folder, plan)
    for i in range(len(rows)+1, RUNS+1):
        check_current(backend)
        validate(definition)
        run = folder/f"run_{i:02}"
        run.mkdir(exist_ok=False)
        save(run/"intent.json", dict(index=i, created_utc=now(), shots=2*SHOTS))
        tracker = backend.client.submit_circuit_job(definition)
        uid = str(tracker.job_id)
        save(run/"job.json", dict(job_id=uid))
        print(f"{i}/{RUNS} job {uid}", flush=True)
        receive(IQMJob(backend, tracker), run, uid)
        rows = audit(folder, plan)
        print(f"{i}/{RUNS} complete.", flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Check Emerald calibration and payload")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit", action="store_true", help="Start a new 81,920-shot series")
    mode.add_argument("--collect", action="store_true", help="Retrieve existing IDs only")
    mode.add_argument("--resume", action="store_true", help="Authorize remaining jobs after an audit")
    args = parser.parse_args()
    if (args.submit or args.resume) and not args.live:
        parser.error("Submission requires --live")
    pair, plan = frozen()
    if args.collect:
        print("Collection only. No submissions.")
        audit(DEST, plan, retrieve=lambda uid: connect().retrieve_job(uid))
        return
    rows = audit(DEST, plan, offline=not args.live) if DEST.exists() else []
    remaining = RUNS-len(rows)
    print("Emerald | Cluster-21 | QB16 |", remaining, "results outstanding.")
    if not remaining or not args.live:
        print("Offline review. No submission.")
        return
    backend = connect()
    check_current(backend)
    validate(backend.create_circuit_job_definition(pair, shots=SHOTS))
    if not (args.submit or args.resume):
        print("Live preflight completed. No submission.")
        return
    if args.resume != DEST.exists():
        raise SystemExit("Check prior series. No new submission.")
    print(f"Authorize {remaining} paid jobs x 2 circuits x 4096 = {8192*remaining} shots.")
    print("Check project, price, balance and pending jobs. No automatic retries.")
    phrase = f"CONFIRM {remaining} JOBS"
    if input(f"Type {phrase} to spend credits: ") != phrase:
        print("Cancelled.")
        return
    execute(backend, DEST, approved=True, resume=args.resume)


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        print("Stopped:", type(exc).__name__, "Check existing jobs. No automatic retry.")
        if sys.stdin.isatty():
            input("Press Enter to close.")
        sys.exit(1)
