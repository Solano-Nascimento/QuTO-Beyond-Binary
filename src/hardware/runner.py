import json, os, time
from qiskit import transpile

def circuit_info(tqc):
    """Сколько CZ и какая глубина у схемы после transpile."""
    ops = tqc.count_ops()
    return {"cz": int(ops.get("cz", 0)), "depth": int(tqc.depth())}

def submit_runs(circuits, backend, name, n_runs=10, shots=4000,
                initial_layout=None, optimization_level=3):
    """Отправляет схемы n_runs раз отдельными jobs.
    Сразу сохраняет Job ID в data/<name>/manifest.json."""
    if not isinstance(circuits, list):
        circuits = [circuits]
    folder = f"data/{name}"
    os.makedirs(folder, exist_ok=True)

    tqcs = transpile(circuits, backend, initial_layout=initial_layout,
                     optimization_level=optimization_level)
    manifest = {
        "name": name,
        "backend": backend.name,
        "shots": shots,
        "n_circuits": len(tqcs),
        "circuit_info": [circuit_info(t) for t in tqcs],
        "initial_layout": initial_layout,
        "optimization_level": optimization_level,
        "submitted_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "job_ids": [],
    }
    jobs = []
    for i in range(n_runs):
        job = backend.run(tqcs, shots=shots)
        jobs.append(job)
        manifest["job_ids"].append(job.job_id())
        # сохраняем после КАЖДОЙ отправки, чтобы ничего не потерять
        with open(f"{folder}/manifest.json", "w") as f:
            json.dump(manifest, f, indent=2)
        print(f"[{name}] отправлен run {i+1}/{n_runs}: {job.job_id()}")
    print("Схема после transpile:", manifest["circuit_info"])
    return jobs

def collect_runs(name, backend, jobs=None):
    """Забирает результаты. Для реального железа — по Job ID из manifest.
    Для симулятора передай jobs, которые вернул submit_runs."""
    folder = f"data/{name}"
    with open(f"{folder}/manifest.json") as f:
        manifest = json.load(f)

    all_counts = []
    for i, job_id in enumerate(manifest["job_ids"]):
        path = f"{folder}/run_{i:02d}.json"
        if os.path.exists(path):  # уже скачано раньше
            with open(path) as f:
                all_counts.append(json.load(f)["counts"])
            continue
        job = jobs[i] if jobs else backend.retrieve_job(job_id)
        counts = job.result().get_counts()
        if not isinstance(counts, list):
            counts = [counts]
        with open(path, "w") as f:
            json.dump({"run": i, "job_id": job_id, "counts": counts}, f)
        all_counts.append(counts)
        print(f"[{name}] получен run {i+1}/{len(manifest['job_ids'])}")
    return all_counts