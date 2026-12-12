"""Generate offline runner_v2 manifests for separate Emerald path sizes."""
import argparse
from pathlib import Path

from iqm.qiskit_iqm import IQMFakeAphrodite

from src.cluster import create_linear_cluster
from src.cluster_emerald import choose, profile
from src.cluster_two import measurements
from src.hardware import runner_v2


def preflight(snapshot, n, root, shots=4096):
    calibration, nodes, edges = profile(snapshot)
    path = choose(nodes, edges, n)
    backend = IQMFakeAphrodite()
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    layout = [names.index(q) for q in path]
    state = create_linear_cluster(n, parallel=True)
    settings = [dict(label=c.name, circuit=c, shots=shots, info={"color": i})
                for i, c in enumerate(measurements(state))]
    exp, compiled = runner_v2.prepare(
        f"offline_cluster_{n}", settings, backend, initial_layout=layout, root=str(root),
        meta=dict(origin="offline_fake_aphrodite", snapshot=calibration, path=path,
                  protocol="two-color, parallel CZ", n=n))
    if not exp["same_preparation_prefix"]:
        raise ValueError("Inconsistent preparation")
    for record, circuit in zip(exp["settings"], compiled):
        mapping = [entry["physical"] for entry in record["clbit_to_physical"]]
        cut = next(i for i, op in enumerate(circuit.data) if op.operation.name == "barrier")
        if (mapping != layout or record["cz"] != n-1 or record["extra_cz_from_routing"]
                or any(len(op.qubits) != 1 for op in circuit.data[cut+1:])):
            raise ValueError("Unexpected routing, basis operations or classical mapping")
    return runner_v2.plan(exp, n_reps=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--root", type=Path, default=Path("results/simulated/cluster/preflight"))
    args = parser.parse_args()
    for size in (17, 20):
        preflight(args.snapshot, size, args.root)
