"""Fresh Emerald 21 and QB8 22. Imported functions, no submission on import or CLI."""
from dataclasses import asdict
from hashlib import sha256
import json
from math import isfinite
import os
from uuid import UUID

from iqm.iqm_client import CircuitJobDefinition
from iqm.pulse import Circuit, CircuitOperation
from iqm.qiskit_iqm.iqm_job import IQMJob

from src.cluster21_fresh import (MANIFEST, NATIVE, SERIES, SNAPSHOT, current,
                                 digest, job_metadata, read)
from src.cluster_scale_series import analyze, now, summarize

PLAN_HASH = "207406d9d6937a9ff432f96b8f928142caad244e32cfab575a1010244c2a40c8"
HASH22 = "b73ce7ec716c86a32ece185022b066f4807276e5daa7de480332f1a3056556ba"
SERIES22 = SERIES.parent/"emerald22_qb8_c4624b70"
APPROVAL22 = "EMERALD QB8 FRESH TEN"
ALERT, RATE = 80, 0.75
APPROVAL = "APPROVE EMERALD C4624B70 10 JOBS WITHIN BALANCE"


def record(path, data):
    """Exclusive durable write. A partial record blocks dispatch."""
    encoded = json.dumps(data, indent=2, allow_nan=False)
    with path.open("x") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())


def frozen(*, qb8=False):
    if qb8:
        from src.cluster22_matched import OUT, confirmation
        content = (OUT/"confirmation.json").read_bytes()
        jobs, plan = confirmation()
        if sha256(content).hexdigest() != HASH22 or plan != json.loads(content) or plan["tip"] != "QB8":
            raise ValueError("Frozen QB8 plan changed")
        plan["layout"] = plan["experiment"]["layout"]
        plan["metadata"] = job_metadata(jobs[0], [plan["layout"]])
        verify(jobs[0], plan)
        return plan, jobs[0]
    content = MANIFEST.read_bytes()
    if sha256(content).hexdigest() != PLAN_HASH:
        raise ValueError("Frozen plan changed")
    plan = json.loads(content)
    pair = [Circuit(name=c["name"], metadata=c["metadata"],
                    instructions=tuple(CircuitOperation(**dict(op, locus=tuple(op["locus"])))
                                       for op in c["instructions"]))
            for c in read(MANIFEST.with_suffix(".native.json"))]
    definition = CircuitJobDefinition(circuits=pair, shots=4096, calibration_set_id=SNAPSHOT)
    verify(definition, plan)
    return plan, definition


def verify(definition, plan):
    if ([digest(asdict(c)) for c in definition.circuits] != plan["native_sha256"]
            or definition.calibration_set_id != SNAPSHOT or definition.qubit_mapping
            or job_metadata(definition, [plan["layout"]]) != plan["metadata"]):
        raise ValueError("Native payload mismatch")


def collect(backend, folder, uid, tracker=None, *, qb8=False):
    """Read an existing ID only. Never dispatch or cancel."""
    job = backend.retrieve_job(uid) if tracker is None else IQMJob(backend, tracker)
    if str(job.job_id()) != uid:
        raise ValueError("Retrieved wrong job")
    result = job.result(timeout=7200, cancel_after_timeout=False)
    if not (folder/"raw.json").exists():
        record(folder/"raw.json", dict(job_id=str(result.job_id), success=result.success,
               counts=result.get_counts(), names=[r.header["name"] for r in result.results],
               calibration_ids=[str(r.calibration_set_id) for r in result.results],
               collected_utc=now()))
    tracker = job._job_tracker
    verify(tracker.payload(), frozen(qb8=qb8)[0])
    events = tracker.job_data.timeline
    starts = [e.timestamp for e in events if e.status == "execution_started"]
    ends = [e.timestamp for e in events if e.status == "execution_ended"]
    if len(starts) != 1 or len(ends) != 1:
        raise RuntimeError("Cannot verify execution time. Check billing before continuing")
    record(folder/"usage.json", dict(job_id=uid, start=starts[0].isoformat(),
           end=ends[0].isoformat(), seconds=(ends[0]-starts[0]).total_seconds()))


def audit(*, recover_backend=None, qb8=False):
    """Offline by default. Optional recovery reads known jobs only."""
    plan, _ = frozen(qb8=qb8)
    series = SERIES22 if qb8 else SERIES
    manifest_hash = HASH22 if qb8 else PLAN_HASH
    rows, costs, ids = [], [], []
    if series.is_symlink():
        raise ValueError("Unexpected archive link")
    for i, folder in enumerate(sorted(series.glob("run_*")), 1):
        if i > 10 or folder.is_symlink() or folder.name != f"run_{i:02}":
            raise ValueError("Unexpected series structure")
        if not (folder/"job.json").exists():
            raise RuntimeError("Ambiguous dispatch. Inspect provider history. Never resubmit")
        intent = read(folder/"intent.json")
        if ((intent["index"], intent["manifest"], intent["shots"]) != (i, manifest_hash, 8192)
                or intent["snapshot"] != str(SNAPSHOT) or intent["native_sha256"] != plan["native_sha256"]):
            raise ValueError("Wrong intent")
        uid = read(folder/"job.json")["job_id"]
        if str(UUID(uid)) != uid or uid in ids or uid == plan.get("excluded_pilot"):
            raise ValueError("Invalid or repeated job ID")
        ids.append(uid)
        if not (folder/"usage.json").exists():
            if recover_backend is None:
                raise RuntimeError("Known ID pending. Use collection only")
            collect(recover_backend, folder, uid, qb8=qb8)
        row = analyze(read(folder/"raw.json"), plan, uid, calibration=SNAPSHOT, n_qubits=22 if qb8 else 21)
        usage = read(folder/"usage.json")
        seconds = usage["seconds"]
        if usage["job_id"] != uid or not isfinite(seconds) or seconds <= 0:
            raise ValueError("Invalid execution time")
        rows.append(row)
        costs.append(seconds*RATE)
    result = dict(job_ids=ids, rows=rows, estimated_credits=costs)
    if len(rows) == 10:
        stats = {}
        for key in ("half_credit", "two_color"):
            stats[key] = summarize([row[key]["score"] for row in rows])
            stats[key]["individual_passes"] = sum(row[key]["lower95"] > .5 for row in rows)
            stats[key]["passed"] = (stats[key]["pooled_lower95"] > .5 and
                                    (key == "half_credit" or stats["half_credit"]["passed"]))
        result["statistics"] = stats
    return result


def budget(costs, available):
    # Reserve at least 8 credits per remaining job, or the largest observed cost.
    reserve = max([ALERT/10, *costs])
    projected = sum(costs) + reserve*(10-len(costs))
    if not isfinite(available) or projected > available:
        raise RuntimeError("Projected series exceeds available balance")
    if projected > ALERT:
        print("Above planning estimate, projected credits", projected, flush=True)


def execute(backend, *, approval=None, dashboard_clear=False, completed=0, available=80, qb8=False):
    """Explicit start or resume at reviewed index. Never retry interrupted dispatch."""
    if approval != (APPROVAL22 if qb8 else APPROVAL) or dashboard_clear is not True:
        raise PermissionError("Requires spending approval and dashboard duplicate check")
    plan, definition = frozen(qb8=qb8)
    series = SERIES22 if qb8 else SERIES
    manifest_hash = HASH22 if qb8 else PLAN_HASH
    state = audit(qb8=qb8)
    if completed != len(state["rows"]) or (completed == 0 and series.exists()):
        raise RuntimeError("Review archive before resuming")
    for i in range(completed+1, 11):
        budget(state["estimated_credits"], available)
        current(backend)
        verify(definition, plan)
        if i == 1:
            series.mkdir(exist_ok=False)
        folder = series/f"run_{i:02}"
        folder.mkdir(exist_ok=False)
        record(folder/"intent.json", dict(index=i, manifest=manifest_hash, shots=8192,
               created_utc=now(), snapshot=str(SNAPSHOT), native_sha256=plan["native_sha256"]))
        tracker = backend.client.submit_circuit_job(definition)
        uid = str(tracker.job_id)
        record(folder/"job.json", dict(job_id=uid))
        print(i, uid, flush=True)
        if uid in state["job_ids"] or uid == plan.get("excluded_pilot"):
            raise RuntimeError("Repeated job ID")
        collect(backend, folder, uid, tracker, qb8=qb8)
        state = audit(qb8=qb8)
        print("Estimated cumulative credits", sum(state["estimated_credits"]), flush=True)
    if not (series/"summary.json").exists():
        record(series/"summary.json", state)
    return state
