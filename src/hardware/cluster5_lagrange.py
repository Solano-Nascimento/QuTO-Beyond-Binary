"""Five-qubit linear cluster state on LAGRANGE (IQM Spark star) for Part 1, via runner_v2.

The star (centre QB3, leaves QB1, QB2, QB4, QB5) cannot host a 5-node path directly.
Routed preparation (6 CZ): logical 1 starts on the centre; after its two edges a
CZ+SWAP pair (compiled to 2 CZ) moves logical 2 to the centre, then logical 3.

    H on all
    CZ(c, L0)                 edge 0-1
    CZ(c, L1); SWAP(c, L1)    edge 1-2, centre <- logical 2
    CZ(c, L2); SWAP(c, L2)    edge 2-3, centre <- logical 3
    CZ(c, L3)                 edge 3-4
    final positions: l0:L0, l1:L1, l2:L2, l3:c, l4:L3

Witness: Solano's two-colour estimator (src/cluster_two.py): settings even-X and odd-X,
F >= P(A) + P(B) - 1, one-sided 95% Hoeffding penalty. Logical i is read into classical bit i.

Run from the repository root:
  python -m src.hardware.cluster5_lagrange --offline            # DRY RUN on an offline star mock, NO jobs
  python -m src.hardware.cluster5_lagrange                      # DRY RUN, live LAGRANGE backend object, NO jobs
  python -m src.hardware.cluster5_lagrange --submit             # PILOT: 1 repetition = 1 job (asks to type SUBMIT)
  python -m src.hardware.cluster5_lagrange --submit --reps 9    # remaining confirmation repetitions
  python -m src.hardware.cluster5_lagrange --collect <folder>   # retrieve, export ordered counts, preview
Live mode needs the LAGRANGE token file from `lagrangeclient --tokens-file "$HOME/tokens.json"`
(default ~/tokens.json, outside the repository; never commit it). Use --tokens to point elsewhere.
"""
import argparse
import json
import os
import sys
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.providers.fake_provider import GenericBackendV2

from src.cluster_two import estimate
from src.hardware.runner_v2 import collect, plan, prepare, submit

N = 5
LEAVES = ("QB1", "QB2", "QB4", "QB5")
CENTRE = "QB3"


def star_indices(backend, offline):
    if offline:
        names = ["QB1", "QB2", "QB3", "QB4", "QB5"]
    else:
        names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
        edges = {frozenset((names[a], names[b])) for a, b in backend.coupling_map.get_edges()}
        expected = {frozenset((CENTRE, leaf)) for leaf in LEAVES}
        if set(names) != {CENTRE, *LEAVES} or edges != expected:
            sys.exit(f"STOP: backend topology is not the documented LAGRANGE star: {names}, {edges}")
    idx = {name: i for i, name in enumerate(names)}
    return idx[CENTRE], [idx[leaf] for leaf in LEAVES], names


LAGRANGE_URL = "https://spark.quantum.linksfoundation.com"


def connect_live(tokens):
    """Connect as in the PoLiTo Lab notebook: token file only, no other auth source."""
    path = Path(tokens).expanduser()
    if not path.is_file():
        sys.exit(f'STOP: token file not found at {path}. Run: lagrangeclient --tokens-file "$HOME/tokens.json"')
    os.environ["IQM_TOKENS_FILE"] = str(path)
    os.environ.pop("IQM_TOKEN", None)          # never mix two authentication sources
    from iqm.qiskit_iqm import IQMProvider
    return IQMProvider(LAGRANGE_URL).get_backend()


def mock_star():
    c = 2
    cmap = [[c, leaf] for leaf in (0, 1, 3, 4)] + [[leaf, c] for leaf in (0, 1, 3, 4)]
    return GenericBackendV2(num_qubits=5, basis_gates=["r", "cz", "id"], coupling_map=cmap, seed=7)


def routed_prep(c, leaves):
    l0, l1, l2, l3 = leaves
    qc = QuantumCircuit(5, name="cluster5_star_routed")
    qc.h(range(5))
    qc.cz(c, l0)
    qc.cz(c, l1)
    qc.swap(c, l1)
    qc.cz(c, l2)
    qc.swap(c, l2)
    qc.cz(c, l3)
    pos = {0: l0, 1: l1, 2: l2, 3: c, 4: l3}          # logical qubit -> physical wire
    return qc, pos


def settings_for(c, leaves, shots):
    prep, pos = routed_prep(c, leaves)
    out = []
    for color, label in ((0, "even"), (1, "odd")):
        basis = "".join("X" if i % 2 == color else "Z" for i in range(N))
        qc = QuantumCircuit(5, N, name=f"cluster_{basis}")
        qc.compose(prep, inplace=True)
        qc.barrier()
        for i in range(N):
            if i % 2 == color:
                qc.h(pos[i])
        for i in range(N):
            qc.measure(pos[i], i)
        out.append({"label": label, "circuit": qc, "shots": shots,
                    "info": {"basis_logical_order": basis, "logical_to_physical": pos}})
    return out, pos


def validate(exp, pos, shots):
    problems, s = [], exp["settings"]
    if [r["label"] for r in s] != ["even", "odd"]:
        problems.append("settings are not even, odd")
    if any(r["cz"] != 6 for r in s):
        problems.append(f"CZ count != 6: {[r['cz'] for r in s]}")
    if not exp["same_preparation_prefix"]:
        problems.append("preparation differs between the two settings")
    for r in s:
        wiring = {m["clbit"]: m["physical"] for m in r["clbit_to_physical"]}
        if wiring != {i: pos[i] for i in range(N)}:
            problems.append(f"{r['label']}: classical bit i is not read from logical qubit i ({wiring})")
    if sum(r["shots"] for r in s) != 2 * shots:
        problems.append("shot total mismatch")
    return problems


def ordered_counts(folder):
    reps = {}
    for name in sorted(os.listdir(folder)):
        if name.startswith("job_") and name.endswith(".json"):
            with open(os.path.join(folder, name)) as f:
                d = json.load(f)
            for res in d["results"]:
                reps.setdefault(d["rep"], {})[res["label"]] = res["counts"]
    return {rep: (h["even"], h["odd"]) for rep, h in reps.items() if {"even", "odd"} <= set(h)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", type=int, default=2048, help="shots per setting")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--collect", metavar="FOLDER")
    ap.add_argument("--tokens", default="~/tokens.json", help="LAGRANGE token file")
    args = ap.parse_args()

    if args.offline and (args.submit or args.collect):
        sys.exit("--offline cannot submit or collect")
    if args.offline:
        backend = mock_star()
    else:
        backend = connect_live(args.tokens)

    if args.collect:
        collect(args.collect, backend)
        reps = ordered_counts(args.collect)
        out = os.path.join(args.collect, "ordered_counts.json")
        with open(out, "w") as f:
            json.dump({"labels": ["even", "odd"],
                       "repetitions": {str(k): list(v) for k, v in reps.items()}}, f)
        print(f"Complete repetitions: {sorted(reps)} -> {out}")
        for rep, (ev, od) in sorted(reps.items()):
            b = estimate(ev, od, N)
            print(f"rep {rep}: P(even)={b.probabilities[0]:.4f} P(odd)={b.probabilities[1]:.4f} "
                  f"score={b.score:.4f} lower95={b.lower95:.4f} (preview only; certification by Solano/Bereke)")
        return

    c, leaves, names = star_indices(backend, args.offline)
    settings, pos = settings_for(c, leaves, args.shots)
    name = "cluster5_lagrange_" + ("pilot" if args.reps == 1 else f"{args.reps}reps")
    if args.offline:
        name = "DRYRUN_OFFLINE_" + name
    elif not args.submit:
        name = "DRYRUN_" + name
    exp, tqcs = prepare(name, settings, backend, initial_layout=list(range(5)), optimization_level=3,
                        transpile_options={"routing_method": "none", "seed_transpiler": 0},
                        meta={"state": "linear cluster, 5 qubits", "witness": "two-colour (src/cluster_two.py)",
                              "centre": CENTRE, "leaves": list(LEAVES),
                              "logical_to_physical": {str(k): names[v] for k, v in pos.items()}})
    plan(exp, n_reps=args.reps)
    s = exp["settings"]
    print(f"\nBackend: {exp['backend']}")
    print(f"Logical -> physical: {', '.join(f'l{k}->{names[v]}' for k, v in pos.items())}")
    print(f"CZ per circuit: {[r['cz'] for r in s]}   depth: {[r['depth'] for r in s]}")
    print(f"Same preparation in both settings: {exp['same_preparation_prefix']} (prep hash {s[0]['prep_hash']})")
    print(f"Shots per repetition: {sum(r['shots'] for r in s)} ({args.shots} per setting)")

    problems = validate(exp, pos, args.shots)
    if problems:
        print("\nVALIDATION FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("\nVALIDATION PASSED")
    if not args.submit:
        print("Dry run only: no jobs submitted.")
        return
    answer = input(f"Type SUBMIT to send {len(exp['jobs'])} jobs to LAGRANGE: ")
    if answer.strip() != "SUBMIT":
        print("Cancelled: nothing submitted.")
        return
    submit(exp, tqcs, backend)
    print(f"\nSubmitted. Collect later with:\n  python -m src.hardware.cluster5_lagrange --collect {exp['folder']}")


if __name__ == "__main__":
    main()
