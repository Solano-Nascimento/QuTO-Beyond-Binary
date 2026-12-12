"""Audit the archived five-qubit experiment. No backend or network access."""
import csv
import json
from itertools import combinations
from math import isclose, prod
from pathlib import Path
from statistics import mean, stdev

import numpy as np
from qiskit.quantum_info import DensityMatrix
from qiskit_aer.noise import amplitude_damping_error, depolarizing_error

from src.ghz import create_ghz
from src.ghz_witness import estimate_witness, hoeffding_fidelity_lower_bound

ROOT = Path(__file__).resolve().parents[1]
EXP = "results/processed/ghz/ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0"
CAL = "78ca3e2f-e0df-4052-97f9-9072f9c10c58"
LAYOUT = ["QB3", "QB1", "QB2", "QB4", "QB5"]
BITS = np.arange(32)[:, None] >> np.arange(5) & 1
EVEN = BITS.sum(axis=1) % 2 == 0


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def check(ok, label):
    if not ok:
        raise ValueError(f"Audit failed: {label}")


def audit():
    manifest = read(EXP + "_run_manifest.json")
    summary = read(EXP + "_summary.json")
    rows = manifest["runs"]
    check(len(rows) == len({r["job_id"] for r in rows}) == 10, "unique jobs")
    check(["pilot" in r["source_experiment_id"] for r in rows] == [True]+[False]*9, "pilot")
    hist, scores, hashes = [], [], []
    for row in rows:
        rec = read(row["raw_json"])
        meta = read(row["calibration_metadata_json"])
        job = row["job_id"]
        check(rec["job_ids"] == [job] and meta["job_id"] == job
              and rec["status"] == "completed" and rec["data_origin"] == "hardware"
              and rec["experiment_id"] == meta["experiment_id"] == row["source_experiment_id"]
              and rec["run_id"] == meta["run_id"] == row["source_run_id"], job)
        params = meta["job_parameters"]
        check(params["heralding_mode"] == "none" and params["shots"] == 1024
              and params["calibration_set_id"] == meta["calibration_set_id"] == row["calibration_set_id"] == CAL
              and meta["result_calibration_set_ids"] == [CAL, CAL], job)
        check(rec["physical_qubit_mapping"] == [
            dict(logical=i, initial=q, final=q) for i, q in enumerate(LAYOUT)], job)
        hashes.append(meta.get("native_circuit_sha256"))
        with (ROOT / row["raw_csv"]).open(newline="", encoding="utf-8-sig") as file:
            csv_counts = {r["measurement_basis"]: json.loads(r["raw_counts"]) for r in csv.DictReader(file)}
        counts = []
        for basis in "ZX":
            s = rec["settings"][basis]
            c = s["raw_counts"]
            check(s["measurement_basis"] == basis and csv_counts[basis] == c
                  and s["returned_shots"] == s["requested_shots"] == sum(c.values()) == 1024
                  and (s["circuit_depth"], s["two_qubit_gate_count"], s["swap_operations"]) == (7, 4, 0), job)
            counts.append(c)
        e = estimate_witness(*counts, 5)
        for key in ("p_z", "p_x", "fidelity_lower_bound"):
            check(getattr(e, key) == rec[key] == row[key], job)
        scores.append(e.fidelity_lower_bound)
        hist.append([[c.get(f"{i:05b}", 0) for i in range(32)] for c in counts])
    check(hashes[0] is None and len(set(hashes[1:])) == 1 and hashes[1], "native hashes")
    h = np.array(hist)
    pooled = h.sum(axis=0)
    e = estimate_witness(*[{f"{i:05b}": int(v) for i, v in enumerate(c)} for c in pooled], 5)
    lower = hoeffding_fidelity_lower_bound(e)
    margin = (mean(scores)-0.5)/stdev(scores)
    for key, value in zip(("mean_fidelity_lower_bound", "sample_standard_deviation_ddof1", "margin"),
                          (mean(scores), stdev(scores), margin)):
        check(isclose(summary["summary"][key], value), key)
    check(isclose(lower, summary["pooled_confidence_bound"]["one_sided_fidelity_lower_bound"]), "bound")
    print(hashes[1], e, lower, margin, stdev(scores))
    print("Follow-up mean, SD", mean(scores[1:]), stdev(scores[1:]), "scores", scores)
    print("Z 0,31,23,8", pooled[0, [0,31,23,8]])
    quality = read(summary["quality_metric_snapshot"])["data"]
    check(quality["describes_id"] == summary["calibration_set_id"] == CAL and not quality["invalid"], "quality")
    metrics = {o["dut_field"]: o["value"] for o in quality["observations"] if not o["invalid"]}
    rates = np.array([[metrics[f"metrics.ssro.measure.constant.{q}.error_{d}"]
                       for q in LAYOUT] for d in ("0_to_1", "1_to_0")])
    return h/1024, rates


def model(rates, damping=0., gate=0.):
    """Illustrative channels after each logical CX on its two participants."""
    from qiskit.circuit.library import HGate
    rho = DensityMatrix.from_label("00000")
    prep = create_ghz(5)
    for step in prep.data:
        qs = [prep.find_bit(q).index for q in step.qubits]
        rho = rho.evolve(step.operation, qs)
        if len(qs) == 2:
            if gate:
                rho = rho.evolve(depolarizing_error(gate, 2).to_quantumchannel(), qs)
            if damping:
                for q in qs:
                    rho = rho.evolve(amplitude_damping_error(damping).to_quantumchannel(), [q])
    channel = np.eye(1)
    for a, b in rates.T:
        channel = np.kron([[1-a, b], [a, 1-b]], channel)
    z = rho.probabilities()
    for q in range(5):
        rho = rho.evolve(HGate(), [q])
    return np.array([channel @ z, channel @ rho.probabilities()])


def stats(hist):
    z, x = hist
    px = x[EVEN].sum()
    return np.array([z[0], z[-1], px, z[0]+z[-1]+px-1])


def main():
    h, rates = audit()
    a, b = rates
    pred = model(rates)
    np.testing.assert_allclose(stats(pred)[:3], [
        (prod(1-a)+prod(b))/2, (prod(1-b)+prod(a))/2,
        (1+prod(1-a-b)+prod(b-a))/2])
    print("rates", rates, "hardware", stats(h.mean(axis=0)))
    print("predicted Z 23,8", pred[0, [23, 8]])
    for r in (0, 1):
        for d in (0., .01):
            for g in (0., .005):
                print(r, d, g, stats(model(r*rates, d, g)))
    print("basis qubits bits observed model residual SE")
    for i, basis in enumerate("ZX"):
        for size in (1, 2):
            for group in combinations(range(5), size):
                for outcome in range(2**size):
                    bits = f"{outcome:0{size}b}"
                    mask = (BITS[:, group] == list(map(int, bits))).all(axis=1)
                    obs = h[:, i, mask].sum(axis=1)
                    ref = pred[i, mask].sum()
                    print(basis, "/".join(LAYOUT[q] for q in group), bits,
                          *(f"{v:.6f}" for v in (obs.mean(), ref, obs.mean()-ref, obs.std(ddof=1)/np.sqrt(10))))


if __name__ == "__main__":
    main()
