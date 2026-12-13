"""Eight graph-basis targets on the same Garnet path. Offline by default."""
import argparse
import json
from math import log, pi, sqrt
from pathlib import Path
from statistics import mean, stdev

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from src.cluster_packing import evaluate
from src.cluster_two import estimate, measurements
from src.ghz_witness import _normalise_counts
from src.hardware.cluster_garnet import PATH, connect
from src.hardware.preflight import load_edge_benchmark, mock_garnet
from src.hardware.runner_v2 import collect, plan, prepare, submit_and_collect

N, K, SHOTS = 12, 8, 4096
LAYOUT = PATH[:N]
ROOT = Path("results/raw")
NAME = "garnet_cluster12_family"
SERIES = "garnet_confirm_cluster12"
PILOT = ROOT/"garnet_cluster12_family_20261213-100109"


def mask(target):
    """Repeat each label bit on one even and one odd center."""
    if target not in range(K):
        raise ValueError("Invalid target")
    return sum(3 << (4*i) for i in range(3) if target & (1 << i))


def state(target):
    circuit = QuantumCircuit(N)
    for i in range(N):
        circuit.ry(-pi/2 if mask(target) & (1 << i) else pi/2, i)
    for offset in (0, 1):
        for i in range(offset, N-1, 2):
            circuit.cz(i, i+1)
    return circuit


def settings():
    rows = []
    for t in range(K):
        for color, c in enumerate(measurements(state(t))):
            c.name = f"graph_{t:03b}_{color}"
            rows.append(dict(label=c.name, circuit=c, shots=SHOTS,
                             info=dict(target=t, mask=mask(t), color=color)))
    return rows


def metrics(pair, target):
    """Undo expected negative signs by relabeling X outcomes only, q0 rightmost."""
    corrected = []
    for color, h in enumerate(pair):
        counts, _ = _normalise_counts(h, N)
        flip = mask(target) & sum(1 << i for i in range(color, N, 2))
        corrected.append({format(int(k, 2) ^ flip, "012b"): v for k, v in counts.items()})
    return dict(half=evaluate(*corrected, N, half_credit=True).score,
                original=estimate(*corrected, N).score)


def validate(exp):
    rows = exp["settings"]
    if len(rows) != 2*K or exp["initial_layout"] != LAYOUT:
        raise ValueError("Unexpected layout")
    for r, ref in zip(rows, settings()):
        if (r["info"] != ref["info"] or r["label"] != ref["label"] or r["shots"] != SHOTS
                or r["cz"] != N-1 or r["extra_cz_from_routing"]
                or r["virtual_to_physical"] != LAYOUT
                or [m["physical"] for m in r["clbit_to_physical"]] != LAYOUT):
            raise ValueError("Check settings, CZ and wiring")
    hashes = [r["prep_hash"] for r in rows]
    if hashes[::2] != hashes[1::2] or len(set(hashes)) != K:
        raise ValueError("Need one distinct preparation per target, shared across both colors")


def summarize(counts):
    if len(counts) != 2*K or any(sum(h.values()) != SHOTS for h in counts):
        raise ValueError("Incomplete pilot")
    penalty = sqrt(log(K/.05)/SHOTS)
    scores = []
    for t in range(K):
        row = metrics(counts[2*t:2*t+2], t)
        scores.append(dict(target=f"{t:03b}", **row, simultaneous_lower=row["half"]-penalty))
    # Each color alone contains three label bits in its stabilizer syndrome.
    confusion = np.zeros((2, K, K), dtype=int)
    for i, h in enumerate(counts):
        color = i % 2
        for key, freq in h.items():
            bits = [0, *map(int, reversed(key)), 0]
            centers = range(color, N, 4)
            label = sum((sum(bits[j:j+3]) % 2) << k for k, j in enumerate(centers))
            confusion[color, i//2, label] += freq
    return dict(scores=scores, passed=sum(r["simultaneous_lower"] > .5 for r in scores),
                confusion_by_color=confusion.tolist(),
                accuracy_by_color=[float(np.trace(m)/(K*SHOTS)) for m in confusion])


def simulate(circuits, folder):
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error
    vectors = np.array([Statevector(state(t)).data for t in range(K)])
    gram = np.abs(vectors.conj() @ vectors.T)**2
    if not np.allclose(gram, np.eye(K), atol=1e-10):
        raise ValueError("Nonorthogonal targets")
    # Execute the routed mock circuits to catch sign and physical indexing errors.
    ideal = AerSimulator(method="statevector", max_parallel_threads=4).run(
        circuits, shots=256, seed_simulator=123).result().get_counts()
    cross = [[metrics(ideal[2*t:2*t+2], u)["half"] for u in range(K)] for t in range(K)]
    for t, row in enumerate(cross):
        if row[t] != 1 or max(row[:t]+row[t+1:]) > 0:
            raise ValueError("Target cross-check failed")
    noise = NoiseModel()
    noise.add_all_qubit_readout_error(ReadoutError([[.99, .01], [.01, .99]]))
    noise.add_all_qubit_quantum_error(depolarizing_error(.006, 2), "cz")
    # On |0>, Ry(+/- pi/2) is equivalent to H followed by optional Z.
    # Only CZ and measurement are noisy in this synthetic model.
    from src.cluster import create_linear_cluster
    logical = []
    for t in range(K):
        prep = create_linear_cluster(N, parallel=True)
        for i in range(N):
            if mask(t) & (1 << i):
                prep.z(i)
        if not Statevector(prep).equiv(Statevector(state(t))):
            raise ValueError("Clifford preparation mismatch")
        logical.extend(measurements(prep))
    counts = AerSimulator(method="stabilizer", noise_model=noise, max_parallel_threads=4).run(
        logical, shots=SHOTS, seed_simulator=123).result().get_counts()
    report = dict(ideal_gram=gram.tolist(), ideal_cross_scores=cross, synthetic=summarize(counts))
    (folder/"simulation.json").write_text(json.dumps(report, indent=2))
    print("Ideal checks passed. Synthetic passes", report["synthetic"]["passed"],
          "label accuracies", report["synthetic"]["accuracy_by_color"])


def confirmation(exp, folder):
    pilot = json.loads((PILOT/"manifest.json").read_text())
    if exp["settings"] != pilot["settings"] or len(exp["jobs"]) != 10:
        raise ValueError("Check pilot fingerprints or series size")
    seen = {pilot["jobs"][0]["job_id"]}
    runs = []
    for k, job in enumerate(exp["jobs"]):
        if (job["status"] != "collected" or job["job_id"] in seen or job["rep"] != k
                or job["settings"] != list(range(2*K)) or job["shots"] != SHOTS):
            raise ValueError("Check missing or duplicate jobs. Never retry a submission.")
        data = json.loads((folder/f"job_{k:03d}_rep{k:02d}.json").read_text())
        if data["job_id"] != job["job_id"] or data["rep"] != k:
            raise ValueError("Mismatched ID")
        seen.add(job["job_id"])
        for i, (row, ref) in enumerate(zip(data["results"], exp["settings"], strict=True)):
            if row["setting"] != i or row["label"] != ref["label"]:
                raise ValueError("Unexpected order")
        runs.append(summarize([r["counts"] for r in data["results"]]))
    summary = []
    for t in range(K):
        values = [r["scores"][t]["half"] for r in runs]
        mu, sd = mean(values), stdev(values)
        summary.append(dict(target=f"{t:03b}", mean=mu, sd=sd, margin=(mu-.5)/sd if sd else None,
                            simultaneous_lower=mu-sqrt(log(K/.05)/(10*SHOTS))))
    return dict(scores=summary, passed=sum(s["simultaneous_lower"] > .5 for s in summary), runs=runs)


def report(folder, backend=None):
    exp = json.loads((folder/"manifest.json").read_text())
    validate(exp)
    if exp["backend"] != "garnet" or len(exp["jobs"]) not in (1, 10):
        raise ValueError("Wrong pilot")
    if any(j["status"] == "submitted" for j in exp["jobs"]):
        exp = collect(str(folder), backend or connect())
    if len(exp["jobs"]) == 10:
        result = confirmation(exp, folder)
        (folder/"scores.json").write_text(json.dumps(result, indent=2))
        print(json.dumps(result["scores"], indent=2), "Passed", result["passed"])
        return
    job = exp["jobs"][0]
    if job["status"] != "collected":
        raise SystemExit("Check existing job ID. No automatic retry.")
    data = json.loads((folder/"job_000_rep00.json").read_text())
    if data["job_id"] != job["job_id"] or any(
            r["setting"] != i or r["label"] != exp["settings"][i]["label"]
            for i, r in enumerate(data["results"])):
        raise ValueError("Job or circuit order mismatch")
    result = summarize([r["counts"] for r in data["results"]])
    (folder/"scores.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--offline", action="store_true")
    action.add_argument("--live", action="store_true")
    action.add_argument("--submit", action="store_true")
    action.add_argument("--collect", type=Path)
    parser.add_argument("--confirm", action="store_true", help="Ten fresh jobs excluding the pilot")
    args = parser.parse_args()
    if args.collect:
        return report(args.collect)
    name = SERIES if args.confirm else NAME
    reps = 10 if args.confirm else 1
    if args.submit:
        for path in ROOT.glob(name+"_*/manifest.json"):
            if any(j["status"] != "planned" for j in json.loads(path.read_text())["jobs"]):
                print("Existing pilot. Collection only.", path.parent)
                return report(path.parent)
    live = args.live or args.submit
    backend = connect() if live else mock_garnet(load_edge_benchmark())
    if live and backend.name != "garnet":
        raise ValueError("Expected Garnet")
    rows = settings()
    exp, circuits = prepare(name, rows, backend, initial_layout=LAYOUT,
        root=str(ROOT) if args.submit else "results/simulated",
        transpile_options=dict(num_processes=1, seed_transpiler=42, routing_method="none"),
        meta=dict(primary="half", alpha=.05, targets=K, protocol="confirmation" if args.confirm else "exploratory pilot",
                  calibration_set_id=str(getattr(backend, "_calibration_set_id", None))))
    validate(exp)
    if args.confirm and live and exp["settings"] != json.loads((PILOT/"manifest.json").read_text())["settings"]:
        raise ValueError("Native circuits changed since the pilot")
    plan(exp, n_reps=reps, max_circuits_per_job=100)
    print("Eight distinct preparations verified. Both colors match within each target.")
    if not live:
        simulate(circuits, Path(exp["folder"]))
    elif args.submit and input(f"Type SUBMIT for {reps} Garnet jobs, {65536*reps} shots: ").strip() == "SUBMIT":
        submit_and_collect(exp, circuits, backend)
        report(Path(exp["folder"]), backend)


if __name__ == "__main__":
    main()
