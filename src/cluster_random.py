"""Offline random stabilizer measurements for a linear graph state."""
import argparse
from math import log, sqrt
from statistics import mean, stdev

import numpy as np
from qiskit_aer import AerSimulator

from src.cluster import create_linear_cluster
from src.cluster_emerald import choose, noise_model, profile
from src.cluster_two import estimate, measurements
from src.cluster_witness import pauli_expectation, pauli_measurement_circuit
from src.ghz_witness import _normalise_counts


def signed_term(n, mask):
    """Multiply the generators selected by mask. Bit 0 is logical q0."""
    if type(n) is not int or n < 2 or type(mask) is not int or not 0 <= mask < 1 << n:
        raise ValueError("Invalid path length or generator mask")
    z = ((mask << 1) ^ (mask >> 1)) & ((1 << n)-1)
    edges = (mask & (mask >> 1)).bit_count()
    ys = (mask & z).bit_count()
    sign = (-1)**(edges + ys//2)
    return sign, tuple("IXZY"[((mask >> i) & 1) + 2*((z >> i) & 1)] for i in range(n))


def random_settings(state, k, seed, shots):
    """Sample with replacement. Keep repeated masks and identity draws."""
    n = state.num_qubits
    if n > 62 or type(k) is not int or k < 2 or type(shots) is not int or shots < 1:
        raise ValueError("Expected n <= 62, at least two draws and positive shots")
    rng = np.random.default_rng(seed)
    prep = state.copy()
    prep.barrier()
    settings = []
    for i, mask in enumerate(rng.integers(1 << n, size=k).tolist()):
        sign, term = signed_term(n, mask)
        circuit = pauli_measurement_circuit(prep, term)
        circuit.name = f"draw_{i}"
        settings.append(dict(label=circuit.name, circuit=circuit, shots=shots,
                             info=dict(mask=mask, sign=sign, pauli="".join(term))))
    return settings


def random_score(settings, counts, alpha=.05):
    """One bounded observation per independent setting, regardless of shots."""
    if len(settings) != len(counts) or len(settings) < 2 or not 0 < alpha < 1:
        raise ValueError("Check draw count and alpha")
    values = []
    for setting, histogram in zip(settings, counts):
        info = setting["info"]
        term = tuple(info["pauli"])
        clean, size = _normalise_counts(histogram, len(term))
        if size != setting["shots"] or signed_term(len(term), info["mask"]) != (info["sign"], term):
            raise ValueError("Unexpected shot count or stabilizer metadata")
        values.append(info["sign"] * pauli_expectation(clean, term)[0])
    k = len(values)
    return dict(score=mean(values), se=stdev(values)/sqrt(k),
                lower=mean(values)-sqrt(2*log(1/alpha)/k))


def study(snapshot, n, rep, draws=(16, 32, 64, 128, 256, 512), budget=8192):
    _, nodes, edges = profile(snapshot)
    layout = choose(nodes, edges, n)
    sim = AerSimulator(method="stabilizer", noise_model=noise_model(layout, nodes, edges),
                       max_parallel_threads=4)
    state = create_linear_cluster(n, parallel=True)
    for k in (2, *draws):
        if budget % k:
            raise ValueError("Each method must use the exact same shot budget")
        shots = budget // k
        seed, sampling = map(int, np.random.SeedSequence([42, n, k, rep]).generate_state(2))
        if k == 2:
            circuits = measurements(state)
        else:
            settings = random_settings(state, k, seed, shots)
            circuits = [s["circuit"] for s in settings]
        result = sim.run(circuits, shots=shots, seed_simulator=sampling).result()
        if not result.success:
            raise RuntimeError("Aer simulation failed")
        counts = result.get_counts()
        if k == 2:
            bound = estimate(*counts, n)
            score, lower = bound.score, bound.lower95
        else:
            row = random_score(settings, counts)
            score, lower = row["score"], row["lower"]
        yield k, score, lower


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot")
    parser.add_argument("--sizes", type=int, nargs="+", default=[17, 20])
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    print("n,rep,circuits,score,individual_lower95", flush=True)
    for size in args.sizes:
        for index in range(args.runs):
            for k, score, lower in study(args.snapshot, size, index):
                print(size, index, k, score, lower, sep=",", flush=True)
