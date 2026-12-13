"""Manual Emerald screens. No network or paid jobs by default."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
from getpass import getpass, GetPassWarning
import json
from pathlib import Path
from math import sqrt, log
from statistics import mean, stdev
import sys
import warnings

from qiskit import transpile
from src.emerald_screen import analyze, build, layouts
from src.hardware.runner_v2 import _serialize, _hash

ROOT = Path("results/raw")
MODES = ("scale","ghz","dd","random22","grids","neighbors","confirm22")


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)


def connect(cal=None):
    from iqm.qiskit_iqm import IQMProvider
    if not sys.stdin.isatty():
        raise SystemExit("Use an interactive terminal")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        token = getpass("IQM token (hidden, blank cancels): ").strip()
    if not token:
        raise SystemExit("Cancelled")
    provider = IQMProvider("https://resonance.iqm.tech", quantum_computer="emerald", token=token)
    backend = provider.get_backend()
    uid = backend.client.get_dynamic_quantum_architecture(None).calibration_set_id
    if backend.name != "emerald" or (cal and str(uid)!=cal):
        raise ValueError("Check Emerald calibration")
    return provider.get_backend(calibration_set_id=uid),str(uid)


def batches(mode, size):
    if mode=="confirm22":
        if size!=960:
            raise ValueError("Expected ten runs of 96 settings")
        return [(False,i,i+96) for i in range(0,size,96)]
    if mode == "grids":
        return [(False,0,size)]*10
    if mode == "dd":
        return [(flag,0,size) for flag in (False,True,True,False)]
    return [(False,start,min(size,start+64)) for start in range(0,size,64)]


def compile_rows(backend, rows):
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    native, prefixes = [], {}
    for first in range(0,len(rows),64 if rows[0]["tag"]=="random" else 1):
        block = rows[first:first+(64 if rows[0]["tag"]=="random" else 1)]
        path = block[0]["path"]
        layout = [names.index(q) for q in path]
        cs = transpile([r["circuit"] for r in block],backend,initial_layout=layout,
                       seed_transpiler=42,optimization_level=1,routing_method="none",num_processes=1)
        for r,c in zip(block,cs,strict=True):
            wires = {c.find_bit(op.clbits[0]).index:c.find_bit(op.qubits[0]).index
                     for op in c.data if op.operation.name=="measure"}
            prefix = _serialize(c,stop_at_first_barrier=True)
            ops = c.count_ops()
            if (c.name!=r["label"] or ops.get("cz",0)!=r["cz"] or ops.get("swap")
                    or wires!=dict(enumerate(layout)) or ops.get("measure")!=len(path)
                    or prefixes.setdefault(r["tag"],prefix)!=prefix):
                raise ValueError(f"Native mismatch for {r['label']}")
            r.update(depth=c.depth(),prefix=_hash(prefix),fingerprint=_hash(_serialize(c)))
            native.append(c)
    return native


def definition(backend, cs, shots, flag, cal):
    from iqm.iqm_client import CircuitCompilationOptions, DDMode
    dd = DDMode.ENABLED if flag else DDMode.DISABLED
    job = backend.create_circuit_job_definition(cs,shots=shots,
        circuit_compilation_options=CircuitCompilationOptions(dd_mode=dd))
    if (str(job.calibration_set_id)!=cal or job.dd_mode!=dd or job.shots!=shots
            or [c.name for c in job.circuits]!=[c.name for c in cs]):
        raise ValueError("Check DD, calibration, order and shots")
    return job


def receive(job, folder):
    res = job.result(timeout=7200,cancel_after_timeout=False)
    if not res.success or str(res.job_id)!=read(folder/"job.json")["job_id"]:
        raise ValueError("Job incomplete or identifier mismatch")
    save(folder/"raw.json",dict(job_id=str(res.job_id),counts=res.get_counts(),
        names=[r.header["name"] for r in res.results],
        calibration_ids=[str(r.calibration_set_id) for r in res.results],
        collected_utc=datetime.now(timezone.utc).isoformat()))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def audit(folder, *, partial=False):
    plan = read(folder/"manifest.json")
    mode,rows,shots = plan["mode"],plan["rows"],plan["shots"]
    seen,counts,reports = set(),[],[]
    if mode=="confirm22":
        pilot = ROOT/"emerald_screen_random22_v1"
        seen.update(read(p/"job.json")["job_id"] for p in pilot.glob("job_*"))
        expected = build(mode,plan["config"])
        if (shots!=8 or len(seen)!=16 or
                [(r["info"],r["path"]) for r in rows] !=
                [(json.loads(json.dumps(r["info"])),list(r["path"])) for r in expected]):
            raise ValueError("Check pilot IDs and fixed confirmation design")
    if mode=="grids":
        pilot = ROOT/"emerald_screen_scale_v1"
        seen.add(read(pilot/"job_000/job.json")["job_id"])
        if rows != read(pilot/"manifest.json")["rows"][-4:]:
            raise ValueError("Grid fingerprint mismatch")
    for k,(flag,start,end) in enumerate(batches(mode,len(rows))):
        run = folder/f"job_{k:03d}"
        if partial and not run.exists():
            if any((folder/f"job_{j:03d}").exists() for j in range(k+1,len(plan["batches"]))):
                raise ValueError("Gap in series")
            return k
        if partial and not (run/"raw.json").is_file():
            raise SystemExit(f"Unresolved dispatch in {run}. Check provider, use --collect only.")
        raw = read(run/"raw.json")
        uid = read(run/"job.json")["job_id"]
        if (not uid or uid in seen or raw["job_id"]!=uid
                or raw["names"]!=[r["label"] for r in rows[start:end]]
                or raw["calibration_ids"]!=[plan["calibration"]]*(end-start)
                or len(raw["counts"])!=end-start or read(run/"intent.json")["dd"]!=flag
                or any(sum(h.values())!=shots for h in raw["counts"])):
            raise ValueError(f"Check returned data for job {k}")
        seen.add(uid)
        if mode=="grids":
            reports.append(analyze(mode,rows,raw["counts"],shots))
        elif mode=="dd":
            reports.append(dict(dd=flag,values=analyze(mode,rows,raw["counts"],shots)))
        else:
            counts.extend(raw["counts"])
    if partial:
        return len(plan["batches"])
    if mode=="grids":
        result = dict(runs=reports)
        for tag in ("grid3x3","grid2x5"):
            scores = [r[tag]["score"] for r in reports]
            mu,sd = mean(scores),stdev(scores)
            result[tag] = dict(mean=mu,sd=sd,margin=(mu-.5)/sd if sd else None,
                               simultaneous_lower=mu-sqrt(log(40)/(10*shots)))
    elif mode=="dd":
        result = dict(blocks=reports)
        for tag in ("ghz14","ghz15"):
            scores = [r["values"][tag]["score"] for r in reports]
            result[tag+"_on_minus_off"] = (scores[1]+scores[2]-scores[0]-scores[3])/2
    else:
        result = analyze(mode,rows,counts,shots)
        if mode=="confirm22":
            runs = [analyze(mode,rows[a:b],counts[a:b],shots)["score"]
                    for _,a,b in batches(mode,len(rows))]
            sd = stdev(runs)
            result.update(runs=runs,sd=sd,margin=(mean(runs)-.5)/sd if sd else None,
                          passed=result["lower"]>.5)
            import csv
            with (folder/"confirmation.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f)
                w.writerow(["Target",*[f"run_{i+1}" for i in range(10)],"Mean","Sample SD","Margin","Pointwise lower","Passed"])
                w.writerow(["Cluster-22 random",*runs,result["score"],sd,result["margin"],result["lower"],result["passed"]])
    if not (folder/"scores.json").exists():
        save(folder/"scores.json",result)
    print(json.dumps(result,indent=2))
    return result


def recover(folder):
    plan = read(folder/"manifest.json")
    backend = None
    for i,_ in enumerate(plan["batches"]):
        run = folder/f"job_{i:03d}"
        if (run/"raw.json").exists():
            continue
        if not (run/"job.json").exists():
            raise SystemExit(f"No ID at {run}. Check provider. No submission.")
        if backend is None:
            backend,_ = connect(plan["calibration"])
        receive(backend.retrieve_job(read(run/"job.json")["job_id"]),run)
    audit(folder)


def simulate(mode,rows,shots):
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error
    noise = NoiseModel()
    noise.add_all_qubit_readout_error(ReadoutError([[.99,.01],[.01,.99]]))
    noise.add_all_qubit_quantum_error(depolarizing_error(.006,2),["cz","cx"])
    for model in (None,noise):
        sim = AerSimulator(method="stabilizer",noise_model=model,max_parallel_threads=4)
        counts = sim.run([r["circuit"] for r in rows],shots=shots,seed_simulator=123).result().get_counts()
        summary = analyze(mode,rows,counts,shots)
        scores = ([1.-max(max(r) for r in summary["error_by_block"])] if mode=="neighbors" else
                  [summary["score"]] if mode in ("random22","confirm22") else
                  [v["score"] for v in summary.values() if "score" in v])
        if model is None and any(s!=1 for s in scores):
            raise ValueError("Ideal test failed")
        print("Ideal" if model is None else "Synthetic",scores)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=MODES)
    action = parser.add_mutually_exclusive_group()
    for flag in ("offline","live","submit","collect","resume"):
        action.add_argument("--"+flag,action="store_true")
    args = parser.parse_args()
    mode = args.mode
    folder = ROOT/("emerald_screen_"+mode+"_v1")
    if args.collect or (args.submit and folder.exists()):
        print("Collection only",folder)
        return recover(folder)
    cfg = layouts()
    rows = build(mode,cfg)
    shots = {"random22":8,"confirm22":8,"neighbors":1024}.get(mode,4096)
    groups = batches(mode,len(rows))
    total = sum((end-start)*shots for _,start,end in groups)
    print(mode,len(groups),"jobs",len(rows),"unique settings",total,"shots total")
    done = 0
    if args.resume:
        if not (folder/"manifest.json").is_file():
            raise SystemExit("No previous manifest. No submission.")
        done = audit(folder,partial=True)
        if done == len(groups):
            return audit(folder)
    live = args.live or args.submit or args.resume
    if live:
        backend,cal = connect()
    else:
        from iqm.qiskit_iqm import IQMFakeAphrodite
        backend,cal = IQMFakeAphrodite(),"mock"
    native = compile_rows(backend,rows)
    print("Native checks passed",cal)
    if not live:
        summary = simulate(mode,rows,shots)
        path = Path("results/simulated/cluster_diagnostics")/f"emerald_screen_{mode}.json"
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(dict(config=cfg,simulation=summary),indent=2))
        return
    definitions = [definition(backend,native[a:b],shots,flag,cal) for flag,a,b in groups]
    if mode=="grids":
        pilot = ROOT/"emerald_screen_scale_v1"
        if (json.loads(json.dumps([asdict(c) for c in definitions[0].circuits])) !=
                read(pilot/"job_000/intent.json")["circuits"][-4:]):
            raise ValueError("Grid instructions differ from pilot")
    manifest = dict(mode=mode,config=cfg,calibration=cal,shots=shots,
        batches=groups,rows=[{k:v for k,v in r.items() if k!="circuit"} for r in rows])
    if args.resume and read(folder/"manifest.json") != json.loads(json.dumps(manifest)):
        raise SystemExit("Calibration or plan changed. No submission.")
    remaining = sum((b-a)*shots for _,a,b in groups[done:])
    if not (args.submit or args.resume) or input(
            f"Type SUBMIT for {len(groups)-done} Emerald jobs and {remaining} shots: ").strip()!="SUBMIT":
        return
    from iqm.qiskit_iqm.iqm_job import IQMJob
    if not args.resume:
        folder.mkdir(exist_ok=False)
        save(folder/"manifest.json",manifest)
    for k,(job,(flag,start,end)) in enumerate(zip(definitions,groups,strict=True)):
        if k<done:
            continue
        if str(backend.client.get_dynamic_quantum_architecture(None).calibration_set_id)!=cal:
            raise ValueError("Calibration changed")
        run = folder/f"job_{k:03d}"
        run.mkdir()
        save(run/"intent.json",dict(dd=flag,start=start,end=end,shots=shots,
            created_utc=datetime.now(timezone.utc).isoformat(),circuits=[asdict(c) for c in job.circuits]))
        tracker = backend.client.submit_circuit_job(job)
        save(run/"job.json",dict(job_id=str(tracker.job_id)))
        print(k+1,len(groups),tracker.job_id,flush=True)
        receive(IQMJob(backend,tracker),run)
        raw = read(run/"raw.json")
        if (raw["names"]!=[r["label"] for r in rows[start:end]]
                or raw["calibration_ids"]!=[cal]*(end-start) or len(raw["counts"])!=end-start
                or any(sum(h.values())!=shots for h in raw["counts"])):
            raise ValueError("Unexpected results. Stopped.")
    audit(folder)


if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        sys.exit(f"Stopped ({type(exc).__name__}). Check manifest and provider IDs. No automatic retry.")
