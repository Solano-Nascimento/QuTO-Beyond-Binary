"""Manual Garnet cluster pilot. --offline, --submit or --collect FOLDER."""
import argparse
from getpass import getpass, GetPassWarning
import json
from pathlib import Path
import sys
import warnings

from src.cluster import create_linear_cluster
from src.cluster_two import measurements, estimate
from src.cluster_packing import evaluate
from src.hardware.preflight import load_edge_benchmark, mock_garnet
from src.hardware.runner_v2 import prepare, plan, submit, collect

# Longest simple path maximizing total Bell agreement in edge_benchmark_garnet.
PATH = [17, 18, 14, 9, 8, 13, 12, 7, 2, 3, 0, 1, 4, 5, 6, 11, 10, 15, 16]
SIZES = (14, 17, 19)
SHOTS = 4096


def settings():
    return [dict(label=f"n{n}_{color}", circuit=c, shots=SHOTS, info=dict(n=n))
            for n in SIZES for color, c in enumerate(
                measurements(create_linear_cluster(n, parallel=True)))]


def analyze(counts):
    if len(counts) != 6 or any(sum(h.values()) != SHOTS for h in counts):
        raise ValueError("Incomplete batch")
    rows = {}
    for i, n in enumerate(SIZES):
        pair = counts[2*i:2*i+2]
        scores = dict(original=estimate(*pair, n), packing=evaluate(*pair, n),
                      half_credit=evaluate(*pair, n, half_credit=True))
        rows[n] = {k: dict(score=v.score, lower95=v.lower95) for k, v in scores.items()}
        for k, v in scores.items():
            print(f"{n} {k:12} {v.score:.6f}  lower95={v.lower95:.6f}")
    return rows


def connect():
    from iqm.qiskit_iqm import IQMProvider
    if not sys.stdin.isatty():
        raise SystemExit("Interactive terminal required")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        token = getpass("IQM token (hidden): ").strip()
    if not token:
        raise SystemExit("Cancelled")
    return IQMProvider("https://resonance.iqm.tech", quantum_computer="garnet",
                       token=token).get_backend()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--submit", action="store_true")
    mode.add_argument("--collect", type=Path)
    args = parser.parse_args()
    batch = settings()
    labels = [s["label"] for s in batch]
    if args.collect:
        folder = args.collect
        exp = json.loads((folder/"manifest.json").read_text())
        if exp["meta"].get("protocol") != "garnet_cluster_v1" or len(exp["jobs"]) != 1:
            raise ValueError("Wrong manifest")
        if exp["jobs"][0]["status"] == "submitted":
            exp = collect(str(folder), connect())
        job = exp["jobs"][0]
        if job["status"] != "collected":
            raise SystemExit("Check manifest and existing job ID before continuing")
        data = json.loads((folder/f"job_000_rep{job['rep']:02d}.json").read_text())
        if data["job_id"] != job["job_id"] or [r["label"] for r in data["results"]] != labels:
            raise ValueError("Unexpected job or settings")
        report = analyze([r["counts"] for r in data["results"]])
        (folder/"scores.json").write_text(json.dumps(report, indent=2))
        return
    backend = mock_garnet(load_edge_benchmark()) if args.offline else connect()
    if not args.offline and backend.name != "garnet":
        raise ValueError("Check backend")
    name = "cluster_garnet" if args.submit else "DRYRUN_cluster_garnet"
    from qiskit.circuit import Qubit
    for s in batch:
        s["circuit"].add_bits([Qubit() for _ in range(len(PATH)-s["info"]["n"])])
    exp, circuits = prepare(name, batch, backend, initial_layout=PATH,
                            root="results/raw" if args.submit else "results/simulated",
                            transpile_options=dict(num_processes=1, seed_transpiler=42,
                                                   routing_method="none"),
                            meta=dict(protocol="garnet_cluster_v1", primary="19 half_credit",
                                      calibration_set_id=str(getattr(backend, "_calibration_set_id", None))))
    plan(exp, n_reps=1)
    for i, r in enumerate(exp["settings"]):
        n = SIZES[i//2]
        if (r["cz"] != n-1 or r["extra_cz_from_routing"] or r["virtual_to_physical"] != PATH
                or [m["physical"] for m in r["clbit_to_physical"]] != PATH[:n]
                or r["prep_hash"] != exp["settings"][i ^ 1]["prep_hash"]):
            raise ValueError("Check native path, wiring or paired preparation")
    print(exp["folder"])
    if args.offline:
        from qiskit_aer import AerSimulator
        from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
        model = NoiseModel()
        model.add_all_qubit_quantum_error(depolarizing_error(.006, 2), "cz")
        model.add_all_qubit_readout_error(ReadoutError([[.99, .01], [.01, .99]]))
        print("Synthetic noise only. CZ depolarization 0.006, readout flips 1%.")
        sim = AerSimulator(method="stabilizer", noise_model=model)
        analyze(sim.run([s["circuit"] for s in batch], shots=SHOTS,
                        seed_simulator=123).result().get_counts())
    if args.submit and input("Type SUBMIT for 1 Garnet job, 24576 shots: ") == "SUBMIT":
        submit(exp, circuits, backend)
        print("python -m src.hardware.cluster_garnet --collect", exp["folder"])


if __name__ == "__main__":
    main()
