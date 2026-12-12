"""One two-setting cluster pilot. Default mode is offline and never submits."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
from getpass import getpass
import hashlib
import json
from pathlib import Path
import sys
from uuid import uuid4

from qiskit import transpile

from src.cluster import create_linear_cluster
from src.cluster_emerald import choose, profile
from src.cluster_two import estimate, measurements
from src.ghz_lagrange import backend_topology, circuit_metrics


def prepare(backend, layout, *, parallel=False):
    names = backend_topology(backend)["index_to_name"]
    n = len(layout)
    if len(set(layout)) != n:
        raise ValueError("Repeated qubit")
    indices = [names.index(q) for q in layout]
    edges = {frozenset(edge) for edge in backend.coupling_map.get_edges()}
    if any(frozenset(pair) not in edges for pair in zip(indices, indices[1:])):
        raise ValueError("Selected path unavailable on this backend")
    circuits = transpile(measurements(create_linear_cluster(n, parallel=parallel)), backend=backend,
                         initial_layout=indices, optimization_level=1, seed_transpiler=42,
                         num_processes=1, routing_method="none")
    metrics = []
    hashes = []
    for c in circuits:
        m = circuit_metrics(c, backend, n)
        cut = next(i for i, op in enumerate(c.data) if op.operation.name == "barrier")
        prefix = [(op.operation.name, [str(p) for p in op.operation.params],
                   [c.find_bit(q).index for q in op.qubits]) for op in c.data[:cut]]
        hashes.append(hashlib.sha256(json.dumps(prefix).encode()).hexdigest())
        wires = {c.find_bit(op.clbits[0]).index: c.find_bit(op.qubits[0]).index
                 for op in c.data if op.operation.name == "measure"}
        if (wires != dict(enumerate(indices)) or c.count_ops().get("cz") != n-1
                or m["two_qubit_gate_count"] != n-1
                or any(len(op.qubits) != 1 for op in c.data[cut+1:])):
            raise ValueError("Unexpected routing, basis operations or classical wiring")
        metrics.append(dict(m, basis=c.name))
    if hashes[0] != hashes[1]:
        raise ValueError("Preparation differs across bases")
    return circuits, dict(layout=layout, settings=metrics, preparation_sha256=hashes[0],
                          cz_order="even_then_odd" if parallel else "sequential")


def submit_one(backend, circuits, plan, directory, *, execute=False):
    """Only call after interactive approval. Preserve job ID before waiting."""
    parts = plan.get("experiments", [plan])
    if (not execute or plan["target"] != "emerald" or not 1 <= len(parts) <= 2
            or len(circuits) != 2*len(parts)):
        raise RuntimeError("Submission disabled")
    directory.mkdir(parents=True, exist_ok=False)

    def save(name, value):
        with (directory / name).open("x", encoding="utf-8") as file:
            json.dump(value, file, indent=2, default=str)

    save("plan.json", plan)
    try:
        job = backend.run(circuits, shots=plan["shots"])
        save("job.json", {"job_id": job.job_id()})
        print("Job ID", job.job_id(), flush=True)
        result = job.result()
        counts = result.get_counts()
        ids = [str(getattr(r, "calibration_set_id", None)) for r in result.results]
        save("raw.json", dict(counts=counts, calibration_ids=ids))
        if (not result.success or len(counts) != len(circuits)
                or ids != [plan["live_calibration"]]*len(circuits)
                or any(sum(c.values()) != plan["shots"] for c in counts)):
            raise ValueError("Check calibration, job status and returned shots")
        bounds = [estimate(*counts[2*i:2*i+2], len(part["layout"]))
                  for i, part in enumerate(parts)]
        if len(parts) == 1:
            save("estimate.json", asdict(bounds[0]))
            return bounds[0]
        summary = {str(len(p["layout"])): asdict(b) for p, b in zip(parts, bounds)}
        save("estimate.json", summary)
        return summary
    except Exception as exc:
        save("failure.json", {"error_type": type(exc).__name__})
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--qubits", type=int, nargs="+", default=[5])
    parser.add_argument("--parallel", action="store_true", help="Schedule disjoint CZ pairs together")
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--live", action="store_true", help="Read Emerald metadata")
    parser.add_argument("--submit-one", action="store_true", help="Request one paid pilot")
    args = parser.parse_args()
    if not 1 <= args.shots <= 4096 or (args.submit_one and not args.live):
        parser.error("Use 1..4096 shots per basis. Submission also requires --live.")
    snapshot, nodes, edges = profile(args.snapshot)
    if len(args.qubits) > 2 or len(set(args.qubits)) != len(args.qubits):
        parser.error("Choose one or two distinct sizes per job.")
    layouts = [choose(nodes, edges, n) for n in args.qubits]
    if args.live:
        if not sys.stdin.isatty():
            parser.error("Use an interactive terminal for the hidden token prompt")
        from iqm.qiskit_iqm import IQMProvider
        token = getpass("Paste your IQM Resonance token here (hidden): ")
        if not token.strip():
            parser.error("Empty token")
        provider = IQMProvider("https://resonance.iqm.tech", quantum_computer="emerald",
                               token=token.strip())
        backend = provider.get_backend()
        current = backend.client.get_dynamic_quantum_architecture(None).calibration_set_id
        backend = provider.get_backend(calibration_set_id=current)
        if str(current) != snapshot:
            print("Snapshot differs from live calibration. Refresh before submission.")
    else:
        print("Offline paths only. No connection or submission.", layouts, snapshot)
        return
    circuits, parts = [], []
    for layout in layouts:
        pair, part = prepare(backend, layout, parallel=args.parallel)
        circuits.extend(pair)
        parts.append(part)
    plan = parts[0] if len(parts) == 1 else dict(experiments=parts)
    plan.update(target="emerald", backend=str(backend.name), live_calibration=str(current),
                snapshot=snapshot, shots=args.shots, total_shots=len(circuits)*args.shots,
                created_utc=datetime.now(timezone.utc).isoformat())
    print(json.dumps(plan, indent=2))
    if not args.submit_one:
        return
    if str(current) != snapshot:
        parser.error("Snapshot mismatch. Use a matching Emerald quality metric set.")
    if input("Check credit cost first. Type SUBMIT EMERALD to spend credits: ") != "SUBMIT EMERALD":
        return
    category = "cluster" if len(parts) == 1 else "cluster_batches"
    folder = Path(__file__).resolve().parents[1] / "results/raw" / category / uuid4().hex
    print("Output directory", folder)
    print(submit_one(backend, circuits, plan, folder, execute=True))


if __name__ == "__main__":
    main()
