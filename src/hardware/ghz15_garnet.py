"""GHZ-15 on IQM Garnet, full modular witness (k = 15), via runner_v2.

Agreed protocol (Bereke, 13 Dec):
  layout (logical order) QB1..QB11, QB13, QB14, QB15, QB19 ; hardware-aware tree (PR #2)
  settings Z, E0..E14 ; Z shots 2732, each E 364 -> 8192 per repetition
  expected 14 CZ per circuit, 0 routing CZ, identical preparation in all settings
  acceptance: direct one-sided 95% lower bound > 0.5 ; no post-selection, no mitigation

Modes (run from the repository root):
  python -m src.hardware.ghz15_garnet                 # DRY RUN, live Garnet backend object, NO jobs
  python -m src.hardware.ghz15_garnet --offline       # DRY RUN on the offline Garnet mock, NO jobs
  python -m src.hardware.ghz15_garnet --submit        # PILOT: 1 repetition = 2 jobs (asks to type SUBMIT)
  python -m src.hardware.ghz15_garnet --submit --reps 10      # confirmation series (after approval)
  python -m src.hardware.ghz15_garnet --collect <folder>      # retrieve results, export ordered counts
"""
import argparse
import json
import os
import sys

from src.ghz_filter import circuits as basis_circuits
from src.ghz_filter import estimate
from src.hardware.preflight import best_group, ghz_from_tree, load_edge_benchmark, mock_garnet
from src.hardware.runner_v2 import collect, plan, prepare, submit

N, K = 15, 15
Z_SHOTS, E_SHOTS = 2732, 364
EXPECTED_QB = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 19]   # Resonance names, logical order
EXPECTED_CZ = N - 1


def build_settings():
    edge_score = load_edge_benchmark()
    group, tree = best_group(edge_score, N)
    if [q + 1 for q in group] != EXPECTED_QB:
        sys.exit(f"STOP: layout {[q + 1 for q in group]} differs from the agreed {EXPECTED_QB}")
    state = ghz_from_tree(group, tree)
    circs = list(basis_circuits(state, K))          # Bereke's/Solano's settings: Z, E0..E14
    settings = []
    for c in circs:
        basis = c.metadata["basis"]
        settings.append({"label": basis, "circuit": c,
                         "shots": Z_SHOTS if basis == "Z" else E_SHOTS,
                         "info": {"angles": list(c.metadata["angles"]),
                                  "sign": c.metadata["sign"],
                                  "weights": list(c.metadata["weights"]), "k": K}})
    return group, tree, settings


def validate(exp, group):
    problems = []
    s = exp["settings"]
    if [r["label"] for r in s] != ["Z"] + [f"E{j}" for j in range(K)]:
        problems.append("setting order is not Z, E0..E14")
    if any(r["cz"] != EXPECTED_CZ for r in s):
        problems.append(f"CZ count != {EXPECTED_CZ}: {[r['cz'] for r in s]}")
    if any(r["extra_cz_from_routing"] != 0 for r in s):
        problems.append("routing CZ present")
    if not exp["same_preparation_prefix"]:
        problems.append("preparation prefix differs between settings")
    for r in s:
        if r["virtual_to_physical"] != group:
            problems.append(f"{r['label']}: layout {r['virtual_to_physical']} != {group}")
        wiring = [m["physical"] for m in r["clbit_to_physical"]]
        if wiring != group:
            problems.append(f"{r['label']}: classical bit i is not read from logical qubit i")
    total = sum(r["shots"] for r in s)
    if total != 8192:
        problems.append(f"shots per repetition = {total}, expected 8192")
    return problems


def summary(exp):
    s = exp["settings"]
    print(f"\nFolder: {exp['folder']}")
    print(f"Backend: {exp['backend']}   calibration: {exp['meta'].get('calibration_set_id')}")
    print(f"Layout (logical order): {['QB%d' % (q + 1) for q in s[0]['virtual_to_physical']]}")
    print(f"CZ per circuit: {sorted({r['cz'] for r in s})}   routing CZ: "
          f"{sorted({r['extra_cz_from_routing'] for r in s})}")
    print(f"Depth Z: {s[0]['depth']}   depth E: {sorted({r['depth'] for r in s[1:]})}")
    print(f"Same preparation in all {len(s)} settings: {exp['same_preparation_prefix']} "
          f"(prep hash {s[0]['prep_hash']})")
    print(f"Shots per repetition: {sum(r['shots'] for r in s)}")


def ordered_counts(folder):
    """Return {rep: [Z, E0..E14 counts]} from runner_v2 job files."""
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
    complete = {rep: [h[l] for l in labels] for rep, h in reps.items() if set(h) == set(labels)}
    return labels, complete


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use the offline Garnet mock")
    ap.add_argument("--submit", action="store_true", help="LIVE submission after approval")
    ap.add_argument("--reps", type=int, default=1, help="1 = pilot (2 jobs)")
    ap.add_argument("--collect", metavar="FOLDER")
    args = ap.parse_args()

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
            e = estimate(counts, N, K)
            print(f"rep {rep}: P_Z={e.p_z:.4f} coherence={e.coherence_filter:.4f} "
                  f"residue={e.residue:.4f} score={e.score:.4f} lower={e.lower:.4f} "
                  f"(preview only; certification by Bereke)")
        return

    group, tree, settings = build_settings()
    cal = None
    for attr in ("calibration_set_id", "_calibration_set_id"):
        cal = cal or getattr(backend, attr, None)
    name = "ghz15_garnet_modular_" + ("pilot" if args.reps == 1 else f"{args.reps}reps")
    if args.offline:
        name = "DRYRUN_OFFLINE_" + name
    elif not args.submit:
        name = "DRYRUN_" + name
    exp, tqcs = prepare(name, settings, backend, initial_layout=group, optimization_level=3,
                        meta={"n": N, "k": K, "tree": [list(e) for e in tree],
                              "calibration_set_id": str(cal) if cal else None,
                              "protocol": "Bereke 13 Dec: raw GHZ-15 Garnet, k=15, Z 2732 / E 364"})
    plan(exp, n_reps=args.reps)
    summary(exp)
    problems = validate(exp, group)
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
    print(f"\nSubmitted. Collect later with:\n  python -m src.hardware.ghz15_garnet --collect {exp['folder']}")


if __name__ == "__main__":
    main()
