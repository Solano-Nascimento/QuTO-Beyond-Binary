"""Offline path selection and calibration-informed Clifford simulation."""
import argparse
import json
from pathlib import Path
from statistics import mean, stdev

from numpy.random import SeedSequence
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

from src.cluster import create_linear_cluster
from src.cluster_two import estimate, measurements


def profile(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data["invalid"] or data["observation_set_type"] != "quality-metric-set":
        raise ValueError("Expected a valid IQM quality metric set")
    metrics = {o["dut_field"]: o["value"] for o in data["observations"]
               if not o["invalid"] and isinstance(o["value"], (int, float))}
    nodes, edges = {}, {}
    for key, value in metrics.items():
        fields = key.split(".")
        if key.startswith("metrics.rb.prx.") and key.endswith(".fidelity:par=d2"):
            q = fields[-2]
            a, b = [metrics.get(f"metrics.ssro.measure.constant.{q}.error_{d}")
                    for d in ("0_to_1", "1_to_0")]
            if None not in (a, b) and 0 <= a <= 1 and 0 <= b <= 1 and 0.5 <= value <= 1:
                nodes[q] = (a, b, 1-value)
        if key.startswith("metrics.irb.cz.") and key.endswith(".fidelity:par=d2") and .25 <= value <= 1:
            u, v = fields[-2].split("__")
            edges[u, v] = edges[v, u] = 1-value
    return data["describes_id"], nodes, edges


def choose(nodes, edges, n, width=512):
    """Beam search for a simple path, using a first-order error proxy."""
    def cost(q):
        a, b, err = nodes[q]
        return (a+b)/2 + 1.5*err

    if not 2 <= n <= len(nodes):
        raise ValueError("Invalid path length for available calibration")
    neighbors = {q: [v for v in nodes if (q, v) in edges] for q in nodes}
    beam = [(cost(q), (q,)) for q in nodes]
    for _ in range(n-1):
        beam = sorted((s+cost(v)+edges[p[-1], v], p+(v,))
                      for s, p in beam for v in neighbors[p[-1]] if v not in p)[:width]
        if not beam:
            raise ValueError("No path found in beam; try a smaller n or a wider beam")
    return beam[0][1]


def noise_model(layout, nodes, edges):
    model = NoiseModel()
    for i, q in enumerate(layout):
        a, b, error = nodes[q]
        model.add_readout_error(ReadoutError([[1-a, a], [b, 1-b]]), [i])
        model.add_quantum_error(depolarizing_error(2*error, 1), "h", [i])
        if i:
            error = edges[layout[i-1], q]
            model.add_quantum_error(depolarizing_error(4*error/3, 2), "cz", [i-1, i])
    return model


def simulate(path, n, runs=10, shots=1024):
    cal, nodes, edges = profile(path)
    layout = choose(nodes, edges, n)
    sim = AerSimulator(method="stabilizer", noise_model=noise_model(layout, nodes, edges),
                       max_parallel_threads=1)
    circuits = measurements(create_linear_cluster(n))
    scores = []
    for child in SeedSequence([42, n]).spawn(runs):
        seed = int(child.generate_state(1)[0])
        data = sim.run(circuits, shots=shots, seed_simulator=seed).result()
        scores.append(estimate(*data.get_counts(), n))
    return dict(origin="simulation", calibration=cal, layout=layout, runs=runs,
                shots_per_basis=shots, mean=mean(e.score for e in scores),
                sample_sd=stdev(e.score for e in scores),
                lower95_above_half=sum(e.lower95 > .5 for e in scores))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--sizes", nargs="+", type=int, default=[5, 10, 20])
    args = parser.parse_args()
    for size in args.sizes:
        print(json.dumps(simulate(args.snapshot, size)))
