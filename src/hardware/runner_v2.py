"""Runner v2: dry-run by default, unequal shots, full execution records.

Usage:
    exp, tqcs = prepare("ghz5_garnet", settings, backend, initial_layout=[...])
    plan(exp, n_reps=10)                       # dry run: writes the plan, submits nothing
    submit(exp, tqcs, backend)                 # live, only after team authorization
    submit_and_collect(exp, tqcs, backend)     # live, waits and saves each result
    collect(exp["folder"], backend)            # retrieve results later, safe to re-run
"""
import json, os, hashlib
from datetime import datetime, timezone
from qiskit import transpile


def _now():
    return datetime.now(timezone.utc).isoformat()


def _serialize(circ, stop_at_first_barrier=False):
    parts = []
    for inst in circ.data:
        name = inst.operation.name
        qubits = [circ.find_bit(q).index for q in inst.qubits]
        params = []
        for p in inst.operation.params:
            try:
                params.append(round(float(p), 10))
            except (TypeError, ValueError):
                params.append(str(p))
        parts.append(f"{name}{qubits}{params}")
        if stop_at_first_barrier and name == "barrier":
            break
    return "|".join(parts)


def _hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _save(exp):
    with open(os.path.join(exp["folder"], "manifest.json"), "w") as f:
        json.dump(exp, f, indent=2)


def prepare(name, settings, backend, initial_layout=None, optimization_level=1,
            root="results/raw", meta=None, transpile_options=None):
    """settings: list of dicts {"label": str, "circuit": QuantumCircuit,
    "shots": int, "info": dict (angles, signs, weights, ...)}.
    Creates a NEW folder; never reuses an existing one."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    folder = os.path.join(root, f"{name}_{stamp}")
    os.makedirs(folder, exist_ok=False)

    circuits = [s["circuit"] for s in settings]
    tqcs = transpile(circuits, backend, initial_layout=initial_layout,
                     optimization_level=optimization_level, **(transpile_options or {}))
    records = []
    for s, logical, tqc in zip(settings, circuits, tqcs):
        ops = tqc.count_ops()
        logical_2q = sum(1 for i in logical.data if i.operation.num_qubits == 2)
        measured = []                       # classical bit -> physical qubit
        for inst in tqc.data:
            if inst.operation.name == "measure":
                measured.append({"clbit": tqc.find_bit(inst.clbits[0]).index,
                                 "physical": tqc.find_bit(inst.qubits[0]).index})
        records.append({
            "label": s["label"], "shots": int(s["shots"]), "info": s.get("info", {}),
            "cz": int(ops.get("cz", 0)), "logical_2q": logical_2q,
            "extra_cz_from_routing": int(ops.get("cz", 0)) - logical_2q,
            "depth": tqc.depth(),
            "virtual_to_physical": list(tqc.layout.final_index_layout()),
            "clbit_to_physical": sorted(measured, key=lambda m: m["clbit"]),
            "prep_hash": _hash(_serialize(tqc, stop_at_first_barrier=True)),
            "circuit_hash": _hash(_serialize(tqc)),
        })

    prep_hashes = {r["prep_hash"] for r in records}
    exp = {"name": name, "folder": folder, "created_at": _now(),
           "backend": backend.name, "optimization_level": optimization_level,
           "transpile_options": transpile_options or {},
           "initial_layout": initial_layout, "meta": meta or {},
           "settings": records,
           "same_preparation_prefix": len(prep_hashes) == 1,
           "jobs": []}
    _save(exp)

    print(f"Folder: {folder}")
    print(f"{'label':>8} {'shots':>6} {'CZ':>4} {'routing CZ':>11} {'depth':>6} prep_hash")
    for r in records:
        print(f"{r['label']:>8} {r['shots']:>6} {r['cz']:>4} "
              f"{r['extra_cz_from_routing']:>11} {r['depth']:>6} {r['prep_hash']}")
    if not exp["same_preparation_prefix"]:
        print("WARNING: preparation prefixes differ between settings!")
    return exp, tqcs


def plan(exp, n_reps=10, max_circuits_per_job=None):
    """Split each repetition and shot group at the Garnet circuit limit."""
    if exp.get("backend") == "garnet":
        max_circuits_per_job = min(100, max_circuits_per_job or 100)
    if max_circuits_per_job is not None and max_circuits_per_job < 1:
        raise ValueError("Invalid circuit limit")
    groups = {}
    for i, r in enumerate(exp["settings"]):
        groups.setdefault(r["shots"], []).append(i)
    exp["jobs"] = []
    for rep in range(n_reps):
        for shots, idxs in sorted(groups.items()):
            chunks = [idxs] if not max_circuits_per_job else \
                [idxs[k:k + max_circuits_per_job] for k in range(0, len(idxs), max_circuits_per_job)]
            for chunk in chunks:
                exp["jobs"].append({"rep": rep, "shots": shots, "settings": chunk,
                                    "status": "planned"})
    _save(exp)
    total_shots = sum(j["shots"] * len(j["settings"]) for j in exp["jobs"])
    print(f"DRY RUN: {n_reps} reps, {len(exp['jobs'])} jobs, "
          f"{sum(len(j['settings']) for j in exp['jobs'])} circuits, {total_shots} total shots")
    return exp


def submit(exp, tqcs, backend):
    """LIVE: only after the team has authorized the budget."""
    if exp.get("backend") == "garnet" and any(
            len(j["settings"]) > 100 for j in exp["jobs"] if j["status"] == "planned"):
        raise ValueError("Garnet accepts at most 100 circuits per job")
    for job in exp["jobs"]:
        if job["status"] != "planned":
            continue
        try:
            j = backend.run([tqcs[i] for i in job["settings"]], shots=job["shots"])
            job.update({"status": "submitted", "job_id": j.job_id(), "submitted_at": _now()})
            print(f"rep {job['rep']} shots {job['shots']}: {j.job_id()}")
        except Exception as e:
            job.update({"status": "submit_failed", "error": repr(e), "failed_at": _now()})
            print(f"rep {job['rep']}: SUBMIT FAILED {e!r}")
        _save(exp)


def submit_and_collect(exp, tqcs, backend):
    """LIVE: submit and collect every job in the same process."""
    if exp.get("backend") == "garnet" and any(
            len(j["settings"]) > 100 for j in exp["jobs"] if j["status"] == "planned"):
        raise ValueError("Garnet accepts at most 100 circuits per job")

    for k, job in enumerate(exp["jobs"]):
        if job["status"] != "planned":
            continue
        try:
            iqm_job = backend.run([tqcs[i] for i in job["settings"]], shots=job["shots"])
            uid = str(iqm_job.job_id())
            job.update({"status": "submitted", "job_id": uid, "submitted_at": _now()})
            print(f"rep {job['rep']} shots {job['shots']}: {uid}", flush=True)
            _save(exp)

            result = iqm_job.result(timeout=7200, cancel_after_timeout=False)
            if not result.success or str(result.job_id) != uid:
                raise ValueError("Provider failure or job ID mismatch")
            counts = result.get_counts()
            if not isinstance(counts, list):
                counts = [counts]
            if len(counts) != len(job["settings"]) or not counts:
                raise ValueError("Missing or unexpected circuit results")
            if any(sum(c.values()) != job["shots"] for c in counts):
                raise ValueError("Incomplete shot count")

            results = []
            for i, c in zip(job["settings"], counts):
                results.append({"setting": i, "label": exp["settings"][i]["label"],
                                "requested_shots": job["shots"],
                                "returned_shots": int(sum(c.values())), "counts": c})
            with open(os.path.join(exp["folder"], f"job_{k:03d}_rep{job['rep']:02d}.json"), "w") as f:
                json.dump({"job_id": uid, "rep": job["rep"], "results": results}, f)
            job.update({"status": "collected", "collected_at": _now()})
            print(f"rep {job['rep']} collected", flush=True)
        except Exception as exc:
            status = "collect_failed" if job["status"] == "submitted" else "submit_failed"
            job.update({"status": status, "error": repr(exc), "failed_at": _now()})
            print(f"rep {job['rep']}: {status.upper()} {exc!r}", flush=True)
        _save(exp)
    done = sum(j["status"] == "collected" for j in exp["jobs"])
    print(f"Collected {done}/{len(exp['jobs'])} jobs")
    return exp


def collect(folder, backend):
    """Retrieve results by job ID. Safe to re-run; keeps failures."""
    with open(os.path.join(folder, "manifest.json")) as f:
        exp = json.load(f)
    for k, job in enumerate(exp["jobs"]):
        if job["status"] != "submitted":
            continue
        try:
            result = backend.retrieve_job(job["job_id"]).result()
            if not result.success or str(result.job_id) != str(job["job_id"]):
                raise ValueError("Provider failure or job ID mismatch")
            counts = result.get_counts()
            if not isinstance(counts, list):
                counts = [counts]
            if len(counts) != len(job["settings"]) or not counts:
                raise ValueError("Missing or unexpected circuit results")
            if any(sum(c.values()) != job["shots"] for c in counts):
                raise ValueError("Incomplete shot count")
            results = []
            for i, c in zip(job["settings"], counts):
                results.append({"setting": i, "label": exp["settings"][i]["label"],
                                "requested_shots": job["shots"],
                                "returned_shots": int(sum(c.values())), "counts": c})
            with open(os.path.join(folder, f"job_{k:03d}_rep{job['rep']:02d}.json"), "w") as f:
                json.dump({"job_id": job["job_id"], "rep": job["rep"], "results": results}, f)
            job.update({"status": "collected", "collected_at": _now()})
        except Exception as e:
            job.update({"status": "collect_failed", "error": repr(e), "failed_at": _now()})
        _save(exp)
    done = sum(j["status"] == "collected" for j in exp["jobs"])
    print(f"Collected {done}/{len(exp['jobs'])} jobs")
    return exp
