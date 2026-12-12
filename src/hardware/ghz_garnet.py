"""Raw GHZ-n on IQM Garnet with the full modular witness (k = n), via runner_v2.

Generalizes ghz15_garnet.py to any n. Layout = best_group(n) on the measured Garnet
coupler benchmark (hardware-aware tree, PR #2), fixed for every setting.

Run from the repository root:
  python -m src.hardware.ghz_garnet --n 14 --e-shots 390                      # DRY RUN, live backend object, NO jobs
  python -m src.hardware.ghz_garnet --n 14 --e-shots 390 --offline            # DRY RUN on the offline mock
  python -m src.hardware.ghz_garnet --n 14 --e-shots 390 --submit             # PILOT: 1 repetition = 2 jobs
  python -m src.hardware.ghz_garnet --n 14 --e-shots 390 --submit --reps 9    # remaining confirmation reps
  python -m src.hardware.ghz_garnet --n 14 --collect <folder>                 # retrieve, export ordered counts

--expect-layout QB2,QB3,... locks the approved layout: the run stops if best_group(n) differs.
"""
import argparse
import json
import os
import sys

from src.ghz_filter import circuits as basis_circuits
from src.ghz_filter import estimate
from src.hardware.preflight import best_group, ghz_from_tree, load_edge_benchmark, mock_garnet
from src.hardware.runner_v2 import collect, plan, prepare, submit


def qb(q):
    return f"QB{q + 1}"


def build_settings(n, z_shots, e_shots, expect_layout):
    group, tree = best_group(load_edge_benchmark(), n)
    names = [qb(q) for q in group]
    if expect_layout and names != expect_layout:
        sys.exit(f"STOP: layout {names} differs from the approved {expect_layout}")
    state = ghz_from_tree(group, tree)
    settings = []
    for c in basis_circuits(state, n):           # Z, E0..E(n-1), Solano's estimator settings
        basis = c.metadata["basis"]
        settings.append({"label": basis, "circuit": c,
                         "shots": z_shots if basis == "Z" else e_shots,
                         "info": {"angles": list(c.metadata["angles"]), "sign": c.metadata["sign"],
                                  "weights": list(c.metadata["weights"]), "k": n}})
    root_h = [i for i in state.data if i.operation.name == "h"][0]
    root = group[state.find_bit(root_h.qubits[0]).index]
    return group, tree, root, settings


def validate(exp, n, group, total_expected):
    problems, s = [], exp["settings"]
    if [r["label"] for r in s] != ["Z"] + [f"E{j}" for j in range(n)]:
        problems.append(f"setting order is not Z, E0..E{n - 1}")
    if any(r["cz"] != n - 1 for r in s):
        problems.append(f"CZ count != {n - 1}: {sorted({r['cz'] for r in s})}")
    if any(r["extra_cz_from_routing"] != 0 for r in s):
        problems.append("routing CZ present")
    if not exp["same_preparation_prefix"]:
        problems.append("preparation prefix differs between settings")
    for r in s:
        if r["virtual_to_physical"] != group:
            problems.append(f"{r['label']}: layout {r['virtual_to_physical']} != {group}")
        if [m["physical"] for m in r["clbit_to_physical"]] != group:
            problems.append(f"{r['label']}: classical bit i is not read from logical qubit i")
    total = sum(r["shots"] for r in s)
    if total != total_expected:
        problems.append(f"shots per repetition = {total}, expected {total_expected}")
    return problems


def ordered_counts(folder):
    with open(os.path.join(folder, "manifest.json")) as f:
        exp = json.load(f)
    labels = [r["label"] for r in exp["settings"]]
    reps = {}
    for name in sorted(os.listdir(folder)):
        if name.startswith("job_") and name.endswith(".json"):
            with open(os.path.join(folder, name)) as f:
                d = json.load(f)
            for res in d["results"]:
                reps.setdefault(d["rep"], {})[res["label"]] = res["counts"]
    return labels, {rep: [h[l] for l in labels] for rep, h in reps.items() if set(h) == set(labels)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--z-shots", type=int, default=2732)
    ap.add_argument("--e-shots", type=int)
    ap.add_argument("--total", type=int, default=8192)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--expect-layout", help="comma-separated approved layout, e.g. QB2,QB3,...")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--collect", metavar="FOLDER")
    args = ap.parse_args()
    n = args.n

    if args.offline and (args.submit or args.collect):
        sys.exit("--offline cannot submit or collect")
    if args.offline:
        backend = mock_garnet(load_edge_benchmark())
    else:
        from src.hardware.connect import get_backend
        backend = get_backend("garnet")

    if args.collect:
        collect(args.collect, backend)
        labels, reps = ordered_counts(args.collect)
        out = os.path.join(args.collect, "ordered_counts.json")
        with open(out, "w") as f:
            json.dump({"labels": labels, "repetitions": {str(k): v for k, v in reps.items()}}, f)
        print(f"Complete repetitions: {sorted(reps)} -> {out}")
        for rep, counts in sorted(reps.items()):
            e = estimate(counts, n, n)
            print(f"rep {rep}: P_Z={e.p_z:.4f} coherence={e.coherence_filter:.4f} "
                  f"residue={e.residue:.4f} score={e.score:.4f} lower={e.lower:.4f} "
                  f"(preview only; certification by Bereke)")
        return

    if not args.e_shots:
        sys.exit("--e-shots is required for a dry run or submission")
    expect = [s.strip() for s in args.expect_layout.split(",")] if args.expect_layout else None
    group, tree, root, settings = build_settings(n, args.z_shots, args.e_shots, expect)

    cal = None
    for attr in ("calibration_set_id", "_calibration_set_id"):
        cal = cal or getattr(backend, attr, None)
    name = f"ghz{n}_garnet_modular_" + ("pilot" if args.reps == 1 else f"{args.reps}reps")
    if args.offline:
        name = "DRYRUN_OFFLINE_" + name
    elif not args.submit:
        name = "DRYRUN_" + name
    exp, tqcs = prepare(name, settings, backend, initial_layout=group, optimization_level=3,
                        meta={"n": n, "k": n, "root": qb(root),
                              "tree": [[qb(a), qb(b)] for a, b in tree],
                              "calibration_set_id": str(cal) if cal else None,
                              "shots": {"Z": args.z_shots, "E": args.e_shots}})
    plan(exp, n_reps=args.reps)

    s = exp["settings"]
    print(f"\nBackend: {exp['backend']}   calibration: {exp['meta']['calibration_set_id']}")
    print(f"Layout (logical order): {[qb(q) for q in group]}")
    print(f"Root: {qb(root)}   tree edges: {sorted(tuple(e) for e in exp['meta']['tree'])}")
    print(f"CZ per circuit: {sorted({r['cz'] for r in s})}   routing CZ: "
          f"{sorted({r['extra_cz_from_routing'] for r in s})}")
    print(f"Depth Z: {s[0]['depth']}   depth E: {sorted({r['depth'] for r in s[1:]})}")
    print(f"Same preparation in all {len(s)} settings: {exp['same_preparation_prefix']} "
          f"(prep hash {s[0]['prep_hash']})")
    print(f"Shots per repetition: {sum(r['shots'] for r in s)}  (Z {args.z_shots} + {n} x {args.e_shots})")

    problems = validate(exp, n, group, args.total)
    if problems:
        print("\nVALIDATION FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("\nVALIDATION PASSED")
    if not args.submit:
        print("Dry run only: no jobs submitted.")
        return
    answer = input(f"Type SUBMIT to send {len(exp['jobs'])} jobs to IQM Garnet: ")
    if answer.strip() != "SUBMIT":
        print("Cancelled: nothing submitted.")
        return
    submit(exp, tqcs, backend)
    print(f"\nSubmitted. Collect later with:\n  python -m src.hardware.ghz_garnet --n {n} --collect {exp['folder']}")


if __name__ == "__main__":
    main()
