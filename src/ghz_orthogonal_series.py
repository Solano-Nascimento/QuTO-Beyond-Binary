"""One matched Garnet screen and a disjoint ten-job confirmation."""
from dataclasses import asdict
from math import log, sqrt
from statistics import mean, stdev
from uuid import UUID

from src.cluster21_fresh import digest, job_metadata
from src.cluster21_runner import record
from src.cluster_confirm import ROOT, read
from src.ghz_orthogonal import TARGETS, adapt_counts
from src.hardware.ghz_orthogonal_garnet import compile_settings

CAL = UUID("07812df3-2b4e-485c-869d-c38f5e4afb33")
SHOTS = 1024
ALPHA = .05 / 4
ROOT_DIR = ROOT/"results/raw/ghz/orthogonal_garnet_07812df3"


def penalty(runs):
    return sqrt(log(1/ALPHA)/(SHOTS*runs))


def current(device):
    arch = device.client.get_dynamic_quantum_architecture(None)
    if device.name != "garnet" or arch.calibration_set_id != CAL:
        raise ValueError("Calibration changed")
    return arch


def compile_batch(device,n):
    arch = current(device)
    quality = device.client.get_quality_metric_set(CAL)
    if quality.invalid or quality.describes_id != CAL or (device.max_circuits is not None and device.max_circuits<8):
        raise ValueError("Calibration or capacity")
    circuits,plan = compile_settings(n,device)
    payload = device.create_circuit_job_definition(circuits, shots=SHOTS)
    path = [f"QB{i+1}" for i in plan["layout"]]
    info = job_metadata(payload,[path]*4)
    if (payload.calibration_set_id != CAL or payload.qubit_mapping or info["shots"] != SHOTS
            or info["heralding"] != "none" or not all(c["wiring_matches"] for c in info["circuits"])):
        raise ValueError("Payload mismatch")
    edges = {frozenset(e) for e in arch.gates["cz"].loci}
    native = [asdict(c) for c in payload.circuits]
    prefixes = []
    for c in native:
        ops = c["instructions"]
        cut, = [i for i,op in enumerate(ops) if op["name"]=="barrier"]
        cz = [frozenset(op["locus"]) for op in ops if op["name"]=="cz"]
        if len(cz)!=n-1 or not set(cz)<=edges or len(set(cz))!=n-1:
            raise ValueError("Native edges")
        prefixes.append(digest(ops[:cut]))
    if prefixes[::2]!=prefixes[1::2] or len(set(prefixes))!=4:
        raise ValueError("Native prefixes")
    current(device)
    plan.update(snapshot=str(CAL),quality_id=str(quality.observation_set_id),path=path,
                names=[c["name"] for c in native], native_sha256=list(map(digest,native)),
                native_prefixes=prefixes, wiring=info, alpha=ALPHA, penalty=penalty(10),
                screen="All four pilot scores strictly above 0.5 + confirmation penalty. "
                       "Otherwise consider GHZ-5 separately. Exclude pilot from all confirmation.",
                confirm="All four pooled lower bounds strictly above 0.5. No postselection.")
    return payload,native,plan


def analyze(raw,plan):
    n = plan["n"]
    if (not raw["success"] or raw["names"] != plan["names"] or raw["calibration_ids"] != [str(CAL)]*8
            or len(raw["counts"])!=8 or any(sum(h.values())!=SHOTS or
            any(len(k)!=n or set(k)-set("01") or type(v)!=int or v<0 for k,v in h.items()) for h in raw["counts"])):
        raise ValueError("Invalid acquisition")
    scores = {}
    for i,t in enumerate(TARGETS):
        est = adapt_counts(*raw["counts"][2*i:2*i+2],n,t)
        scores[t.name] = dict(p_z=est.p_z,p_x=est.p_x,score=est.fidelity_lower_bound,
                              lower=est.fidelity_lower_bound-penalty(1))
    return scores


def summarize(rows):
    if len(rows)!=10:
        raise ValueError("Require ten fresh jobs")
    stats = {}
    for t in TARGETS:
        values = [row[t.name]["score"] for row in rows]
        mu,sd = mean(values),stdev(values)
        stats[t.name] = dict(scores=values,mean=mu,sample_sd=sd,margin=(mu-.5)/sd if sd else None,
                             lower95=mu-penalty(10),individual_passes=sum(x-penalty(1)>.5 for x in values))
    return stats


def folder(n):
    return ROOT/"results/processed/ghz/orthogonal_garnet_07812df3"/f"ghz{n}"


def acquire(device, payload, plan, path):
    from iqm.qiskit_iqm.iqm_job import IQMJob
    from src.cluster_scale_series import now
    current(device)
    if (payload.calibration_set_id!=CAL or payload.shots!=SHOTS or
            [digest(asdict(c)) for c in payload.circuits]!=plan["native_sha256"]):
        raise ValueError("Definition drift")
    path.mkdir(parents=True,exist_ok=False)
    record(path/"intent.json",dict(created=now(),plan_sha256=digest(plan),shots=8*SHOTS))
    tracker = device.client.submit_circuit_job(payload)
    uid = str(tracker.job_id)
    record(path/"job.json",dict(job_id=uid))
    print(path.name,uid,flush=True)
    job = IQMJob(device,tracker)
    return collect(job,path,plan)


def collect(job,path,plan):
    uid = read(path/"job.json")["job_id"]
    if str(job.job_id()) != uid:
        raise ValueError("Wrong tracker")
    result = job.result(timeout=7200,cancel_after_timeout=False)
    raw = dict(job_id=str(result.job_id),success=result.success,counts=result.get_counts(),
               names=[r.header["name"] for r in result.results],
               calibration_ids=[str(r.calibration_set_id) for r in result.results])
    record(path/"raw.json",raw)
    tracker = job._job_tracker
    if raw["job_id"]!=uid or [digest(asdict(c)) for c in tracker.payload().circuits]!=plan["native_sha256"]:
        raise ValueError("Returned job mismatch")
    events = tracker.job_data.timeline
    start, = [e.timestamp for e in events if e.status=="execution_started"]
    end, = [e.timestamp for e in events if e.status=="execution_ended"]
    seconds = (end-start).total_seconds()
    if seconds<=0:
        raise ValueError("Timing")
    record(path/"usage.json",dict(job_id=uid,start=start.isoformat(),end=end.isoformat(),seconds=seconds))
    scores = analyze(raw,plan)
    record(path/"scores.json",scores)
    return uid,seconds,scores


def run(device,n,*,approved=False,confirm=False):
    if approved is not True:
        raise PermissionError
    base = ROOT_DIR/f"ghz{n}"
    if base.exists():
        raise RuntimeError("Prior dispatch. Do not retry")
    payload,native,plan = compile_batch(device,n)
    if digest(plan)!=digest(read(folder(n)/"plan.json")) or digest(native)!=digest(read(folder(n)/"native.json")):
        raise ValueError("Frozen plan mismatch")
    uid,seconds,pilot = acquire(device,payload,plan,base/"pilot")
    print("Pilot",pilot,flush=True)
    if not confirm or not all(v["score"]>.5+penalty(10) for v in pilot.values()):
        return
    times,ids,rows = [seconds],[uid],[]
    for i in range(1,11):
        if .5*(sum(times)+(11-i)*max(times))>40:
            raise RuntimeError("Projected budget exceeded")
        uid,seconds,scores = acquire(device,payload,plan,base/f"run_{i:02}")
        if uid in ids:
            raise RuntimeError("Duplicate job")
        ids.append(uid)
        times.append(seconds)
        rows.append(scores)
    record(base/"summary.json",dict(excluded_pilot=ids[0],job_ids=ids[1:],seconds=times[1:],stats=summarize(rows)))


def audit():
    """Rebuild the four scores from each job with disjoint pilot and confirmation IDs."""
    base = ROOT_DIR/"ghz10"
    plan = read(folder(10)/"plan.json")
    native = read(folder(10)/"native.json")
    if (digest(plan)!="8fe1390fbc93dd85487689bbb067afa8dcc3aef1bfa9700349ddaf670e31f7da"
            or list(map(digest,native))!=plan["native_sha256"]):
        raise ValueError("Frozen definition mismatch")
    rows,ids,times = [],[],[]
    for i in range(11):
        path = base/("pilot" if not i else f"run_{i:02}")
        uid = read(path/"job.json")["job_id"]
        raw = read(path/"raw.json")
        usage = read(path/"usage.json")
        if (not uid or uid in ids or raw["job_id"]!=uid or usage["job_id"]!=uid
                or read(path/"intent.json")["plan_sha256"]!=digest(plan)):
            raise ValueError("Unmatched job")
        scores = analyze(raw,plan)
        if scores!=read(path/"scores.json"):
            raise ValueError("Archived score mismatch")
        if i==0 and min(x["score"] for x in scores.values())<=.5+penalty(10):
            raise ValueError("Pilot failed screen")
        rows.append(scores)
        ids.append(uid)
        times.append(usage["seconds"])
    rebuilt = dict(excluded_pilot=ids[0],job_ids=ids[1:],seconds=times[1:],stats=summarize(rows[1:]))
    if rebuilt!=read(base/"summary.json"):
        raise ValueError("Archive summary mismatch")
    return rebuilt
