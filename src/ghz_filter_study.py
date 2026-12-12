"""Fixed-budget, seeded coverage diagnostic. All measurements are synthetic."""
from statistics import mean, stdev

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector

from src.ghz import create_ghz
from src.ghz_filter import circuits, estimate


def compare():
    rng = np.random.default_rng(42)
    target = DensityMatrix(create_ghz(5))
    other = (Statevector.from_label("00011") - Statevector.from_label("11100")) / np.sqrt(2)
    state = DensityMatrix(.6*target.data + .4*DensityMatrix(other).data)
    for k in (1, 4, 5):
        settings = circuits(QuantumCircuit(5), k)
        sizes = [1024] + [1024//k + int(i < 1024 % k) for i in range(k)]
        samples = []
        for circuit, size in zip(settings, sizes):
            probs = state.evolve(circuit.remove_final_measurements(inplace=False)).probabilities()
            samples.append(rng.multinomial(size, probs/probs.sum(), size=1000))
        estimates = []
        for batch in zip(*samples):
            counts = [{f"{i:05b}": int(row[i]) for i in np.flatnonzero(row)} for row in batch]
            estimates.append(estimate(counts, 5, k))
        scores = [e.score for e in estimates]
        mu, sd = mean(scores), stdev(scores)
        true_score = .2 if k == 1 else .6
        print(k, sizes, "P C D mean SD margin penalty L coverage(score) coverage(F) pass")
        print(*(round(value, 7) for value in (
            mean(e.p_z for e in estimates), mean(e.coherence_filter for e in estimates),
            mean(e.residue for e in estimates), mu, sd, (mu-.5)/sd,
            estimates[0].penalty, mean(e.lower for e in estimates),
            mean(e.lower <= true_score for e in estimates),
            mean(e.lower <= .6 for e in estimates), mean(e.lower > .5 for e in estimates))))


if __name__ == "__main__":
    compare()
