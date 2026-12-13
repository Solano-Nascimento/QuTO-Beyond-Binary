"""Matched Emerald screening, isolated from confirmation and historical archives."""
from dataclasses import asdict
import json
from math import log, sqrt

from src.cluster21_fresh import SNAPSHOT, NATIVE, current, digest, job_metadata, review_job
from src.cluster21_runner import frozen, record
from src.cluster_confirm import ROOT, SHOTS, read
from src.cluster_pilot import prepare
from src.cluster_packing import evaluate
from src.cluster_two import estimate

OUT = ROOT / "results/processed/cluster22_matched_c4624b70"
RAW = ROOT / "results/raw/cluster_batches/cluster22_matched_c4624b70"
TIPS = ("QB15", "QB8")
LABELS = ("control", *TIPS)
THRESHOLD = .5 + sqrt(log(20)/(10*SHOTS))
RULE = ("Require control score > 0.5 and candidate half-credit score > projected "
        "ten-run threshold. Select highest qualifying score, exact tie to QB8. "
        "Pilot is exploratory only. Secondary two-color never selects. "
        "Exclude all pilot data from ten fresh jobs.")


def metrics(quality):
    if quality.invalid or quality.describes_id != SNAPSHOT:
        raise ValueError("Wrong quality calibration")
    values = {o.dut_field:o.value for o in quality.observations if not o.invalid}
    rates = {}
    for tip in TIPS:
        cz, = [v for k,v in values.items() if k.startswith("metrics.irb.cz.")
               and k.endswith(".fidelity:par=d2") and set(k.split(".")[-2].split("__")) == {tip,"QB16"}]
        rates[tip] = dict(cz_error=1-cz,
            initialization=values[f"characterization.model.{tip}.init_error:herald=measure.constant:measure=measure.constant"],
            assignment=values[f"metrics.ssro.measure.constant.{tip}.assignment_error"])
    return rates


def layers(circuit, path):
    index = {q:i for i,q in enumerate(path)}
    edges = [sorted(index[q] for q in op.locus) for op in circuit.instructions if op.name == "cz"]
    expected = [[i,i+1] for parity in (0,1) for i in range(parity,len(path)-1,2)]
    if sorted(edges) != sorted(expected):
        raise ValueError("Wrong CZ path")
    last = [0]*len(path)
    for i,j in edges:
        level = max(last[i],last[j])+1
        if level != 1+i%2:
            raise ValueError("Wrong CZ layering")
        last[i] = last[j] = level
    return max(last)


def compile_batch(backend):
    arch = current(backend)
    parent, _ = frozen()
    if RAW.exists() or (backend.max_circuits is not None and backend.max_circuits < 6):
        raise RuntimeError("Prior dispatch or insufficient batch capacity")
    quality = backend.client.get_quality_metric_set(SNAPSHOT)
    rates = metrics(quality)
    old = read(ROOT/"results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a/plan.json")
    paths, parts, circuits = [], [], []
    for label in LABELS:
        path = parent["layout"] + ([] if label == "control" else [label])
        if path[20] != "QB16" or any(path in (p["layout"],p["layout"][::-1])
                                      for p in old.get("experiments",[old])):
            raise ValueError("Wrong parent or excluded layout")
        pair, part = prepare(backend, path, parallel=True)
        if any(m["depth"] != 5 or m["swap_operations"] for m in part["settings"]):
            raise ValueError("Depth or routing mismatch")
        if label == "control" and part["preparation_sha256"] != parent["preparation_sha256"]:
            raise ValueError("Changed control")
        if label != "control":
            for c in pair:
                c.name += "_"+label
        paths.append(path)
        parts.append(part)
        circuits.extend(pair)
    definition = backend.create_circuit_job_definition(circuits, shots=SHOTS)
    meta = job_metadata(definition, paths)
    native = json.loads(json.dumps([asdict(c) for c in definition.circuits]))
    hashes = [digest(c) for c in native]
    names = [c["name"] for c in native]
    if (len(set(names)) != 6 or hashes[:2] != NATIVE or definition.qubit_mapping
            or definition.calibration_set_id != SNAPSHOT or review_job(meta, expected_calibration=SNAPSHOT)):
        raise ValueError("Native control, calibration or wiring mismatch")
    edges = {frozenset(edge) for edge in arch.gates["cz"].loci}
    for i,c in enumerate(definition.circuits):
        path = paths[i//2]
        if layers(c,path) != 2 or any(frozenset(e) not in edges for e in zip(path,path[1:])):
            raise ValueError("CZ checks failed")
    current(backend)
    return definition, native, dict(snapshot=str(SNAPSHOT), quality_id=str(quality.observation_set_id),
        rates=rates, experiments=parts, labels=list(LABELS), circuits=names, native_sha256=hashes,
        shots=SHOTS, total_shots=6*SHOTS, metadata=meta, cz_layers=2, rule=RULE, threshold=THRESHOLD)


def screen(raw, plan):
    if (not raw["success"] or raw["names"] != plan["circuits"] or len(raw["counts"]) != 6
            or raw["calibration_ids"] != [str(SNAPSHOT)]*6
            or any(sum(h.values()) != SHOTS for h in raw["counts"])):
        raise ValueError("Invalid acquisition")
    scores = {}
    for i,label in enumerate(LABELS):
        pair = raw["counts"][2*i:2*i+2]
        n = len(plan["experiments"][i]["layout"])
        scores[label] = dict(half_credit=asdict(evaluate(*pair,n,half_credit=True)),
                             two_color=asdict(estimate(*pair,n)))
    return dict(scores=scores, selected=select({k:v["half_credit"]["score"] for k,v in scores.items()}))


def select(scores):
    best = max(TIPS, key=lambda tip:(scores[tip],tip=="QB8"))
    return best if scores["control"] > .5 and scores[best] > THRESHOLD else None


PLAN_HASH = "be40aed0994716706886d1dd42efb767d317463d103f9f23c83f2a3ef360c6b0"


def pilot(backend, *, approved=False):
    from iqm.qiskit_iqm.iqm_job import IQMJob
    from src.cluster_scale_series import now
    if approved is not True:
        raise PermissionError("Pilot authorization required")
    definition, native, plan = compile_batch(backend)
    if (digest(plan) != PLAN_HASH or plan != read(OUT/"plan.json")
            or native != read(OUT/"native.json")):
        raise ValueError("Frozen protocol mismatch")
    RAW.mkdir(exist_ok=False)
    record(RAW/"intent.json", dict(created_utc=now(), plan_sha256=PLAN_HASH, shots=6*SHOTS))
    tracker = backend.client.submit_circuit_job(definition)
    uid = str(tracker.job_id)
    record(RAW/"job.json", dict(job_id=uid))
    print(uid, flush=True)
    job = IQMJob(backend,tracker)
    return collect(job)


def collect(job):
    from src.cluster_scale_series import now
    uid = read(RAW/"job.json")["job_id"]
    plan = read(OUT/"plan.json")
    if str(job.job_id()) != uid or digest(plan) != PLAN_HASH:
        raise ValueError("Wrong pilot")
    result = job.result(timeout=7200, cancel_after_timeout=False)
    raw = dict(job_id=str(result.job_id), success=result.success, counts=result.get_counts(),
               names=[r.header["name"] for r in result.results],
               calibration_ids=[str(r.calibration_set_id) for r in result.results], collected_utc=now())
    record(RAW/"raw.json",raw)
    if raw["job_id"] != uid:
        raise ValueError("Returned ID mismatch")
    timeline = job._job_tracker.job_data.timeline
    record(RAW/"timeline.json", [dict(status=e.status, timestamp=e.timestamp.isoformat()) for e in timeline])
    outcome = screen(raw,plan)
    record(RAW/"screen.json",outcome)
    return outcome


def confirmation():
    """Build ten independent, unsubmitted definitions only for the screened winner."""
    from iqm.iqm_client import CircuitJobDefinition
    from iqm.pulse import Circuit, CircuitOperation
    plan = read(OUT/"plan.json")
    raw = read(RAW/"raw.json")
    native = read(OUT/"native.json")
    if (digest(plan) != PLAN_HASH or read(RAW/"intent.json")["plan_sha256"] != PLAN_HASH
            or raw["job_id"] != read(RAW/"job.json")["job_id"]
            or [digest(c) for c in native] != plan["native_sha256"]):
        raise ValueError("Unverified pilot")
    selected = screen(raw,plan)["selected"]
    if selected is None:
        raise ValueError("No qualifying extension")
    i = LABELS.index(selected)
    pair = native[2*i:2*i+2]
    part = plan["experiments"][i]
    jobs = []
    for _ in range(10):
        circuits = [Circuit(name=c["name"], metadata=c["metadata"], instructions=tuple(
            CircuitOperation(**dict(op,locus=tuple(op["locus"]))) for op in c["instructions"])) for c in pair]
        job = CircuitJobDefinition(circuits=circuits, shots=SHOTS, calibration_set_id=SNAPSHOT)
        if (review_job(job_metadata(job,[part["layout"]]),expected_calibration=SNAPSHOT)
                or [digest(asdict(c)) for c in job.circuits] != [digest(c) for c in pair]):
            raise ValueError("Changed confirmation payload")
        jobs.append(job)
    return jobs, dict(snapshot=str(SNAPSHOT), tip=selected, experiment=part,
        excluded_pilot=raw["job_id"], native_sha256=[digest(c) for c in pair],
        circuits=[c["name"] for c in pair], runs=len(jobs), shots_per_circuit=SHOTS,
        total_shots=20*SHOTS, primary="half_credit", secondary="two_color",
        rule="All ten fresh runs. Pooled lower95 > 0.5 for primary, then test secondary.",
        penalty95=sqrt(log(20)/(10*SHOTS)), postselection=False, readout_mitigation=False)
