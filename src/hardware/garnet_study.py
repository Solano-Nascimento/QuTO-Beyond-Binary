"""Manual Garnet follow-ups. Default mode is offline."""
import argparse
import contextlib
import io
import json
from pathlib import Path
from statistics import mean, stdev
from math import sqrt, log

from qiskit import QuantumCircuit
from src.cluster import create_linear_cluster
from src.cluster_two import measurements, estimate
from src.cluster_packing import evaluate
from src.cluster_random import random_settings, random_score
from src.hardware.cluster_garnet import PATH, connect
from src.hardware.preflight import mock_garnet, load_edge_benchmark
from src.hardware.runner_v2 import prepare, plan, submit, submit_and_collect, collect

ALT = PATH[:14] + [10, 15, 16]
PILOT = Path("results/raw/cluster_garnet_20261213-042712/manifest.json")
PILOT15 = Path("results/raw/garnet_scale15_16_20261213-050117/manifest.json")
MODES = ("confirm14", "confirm15", "confirm16", "compare", "random14", "random17",
         "scale15_16", "scale15_16_17", "vote6")
BATCH = ["garnet_compare_20261213-044708", "garnet_confirm14_20261213-044811",
         "garnet_random14_20261213-044837", "garnet_random17_20261213-044900"]


def build(mode):
    rows = []
    def add(tag, path, layers=2):
        n = len(path)
        state = create_linear_cluster(n, parallel=True)
        if layers == 3:
            state = QuantumCircuit(n)
            state.h(range(n))
            for offset in range(3):
                for i in range(offset, n-1, 3):
                    state.cz(i, i+1)
        for i, c in enumerate(measurements(state)):
            rows.append(dict(label=f"{tag}_{i}", shots=4096, circuit=c,
                             info=dict(tag=tag, path=path, layers=layers)))
    if mode == "vote6":
        # QB6 is the endpoint of the 14-site path. QB7 and QB11 are unused.
        for bit, copies in ((0, False), (1, True), (1, False), (0, True)):
            path = [5, 6, 10]
            c = QuantumCircuit(3, 3)
            if bit:
                c.x(0)
            if copies:
                for target in (1, 2):
                    c.h(target)
                    c.cz(0, target)
                    c.h(target)
            c.measure(range(3), range(3))
            label = f"bit{bit}_copies{int(copies)}"
            rows.append(dict(label=label, circuit=c, shots=512,
                             info=dict(tag=label, bit=bit, copies=copies, path=path,
                                       layers=2 if copies else 0)))
    elif mode in ("confirm15", "confirm16"):
        n = int(mode[-2:])
        add(f"alt{n}", ALT[:n])
    elif mode == "scale15_16_17":
        candidates = (
            ("confirmed15", (17, 18, 14, 9, 8, 13, 12, 7, 2, 3, 0, 1, 4, 5, 10)),
            ("candidate16", (18, 14, 9, 8, 13, 12, 7, 2, 3, 0, 1, 4, 5, 10, 15, 16)),
            ("candidate17", (17, 18, 14, 9, 8, 13, 12, 7, 2, 3, 0, 1, 4, 5, 10, 15, 16)),
        )
        for tag, path in candidates:
            add(tag, list(path))
    elif mode == "scale15_16":
        for n in (15, 16):
            add(f"alt{n}", ALT[:n])
        for r in rows:
            r["shots"] = 2048
    elif mode == "compare":
        add("base17", PATH[:17])
        add("alt17", ALT)
        add("three14", PATH[:14], 3)
        add("base14", PATH[:14])
    else:
        n = int(mode[-2:])
        add("base"+str(n), PATH[:n])
        if mode.startswith("random"):
            draws = random_settings(create_linear_cluster(n, parallel=True), 512, 20261213+n, 16)
            for s in draws:
                s["info"].update(path=PATH[:n], tag="random", layers=2)
            rows.extend(draws)
    for r in rows:
        c = r["circuit"]
        full = QuantumCircuit(len(PATH), c.num_clbits, name=c.name)
        full.compose(c, qubits=[PATH.index(q) for q in r["info"]["path"]], inplace=True)
        r["circuit"] = full
    return rows


def check(exp, circuits):
    prefixes = {}
    for r, c in zip(exp["settings"], circuits, strict=True):
        info = r["info"]
        path = info["path"]
        key = (tuple(path), info["layers"], info.get("bit"))
        expected = info["layers"] if "copies" in info else len(path)-1
        if (r["cz"] != expected or r["extra_cz_from_routing"]
                or r["virtual_to_physical"] != PATH
                or [m["physical"] for m in r["clbit_to_physical"]] != path
                or prefixes.setdefault(key, r["prep_hash"]) != r["prep_hash"]
                or c.depth(filter_function=lambda op: op.operation.name == "cz") != info["layers"]):
            raise ValueError(f"Native mismatch {r['label']}")


def score(rows, counts):
    if len(rows) != len(counts) or any(sum(h.values()) != r["shots"]
                                        for r, h in zip(rows, counts)):
        raise ValueError("Incomplete batch")
    out = {}
    if "copies" in rows[0]["info"]:
        for r, h in zip(rows, counts):
            info = r["info"]
            if any(len(s) != 3 or set(s)-set("01") for s in h):
                raise ValueError("Invalid readout bits")
            correct = sum(v for s, v in h.items()
                          if (int(s.count("1") >= 2) if info["copies"] else int(s[-1])) == info["bit"])
            out[r["label"]] = dict(score=correct/r["shots"], errors=r["shots"]-correct)
        return out
    for i in range(0, len(rows), 2):
        info = rows[i]["info"]
        if info["tag"] == "random":
            out["random"] = random_score(rows[i:], counts[i:])
            break
        pair = counts[i:i+2]
        n = len(info["path"])
        for method, result in [("original", estimate(*pair, n)),
                               ("half", evaluate(*pair, n, half_credit=True))]:
            out[info["tag"]+"_"+method] = dict(score=result.score, lower=result.lower95)
    return out


def recover_random(folder, backend, *, control_only=False):
    """Fetch missing settings by existing ID only. Preserve empty returns."""
    manifest = folder/"manifest.json"
    exp = json.loads(manifest.read_text())
    for k, j in enumerate(exp["jobs"]):
        if control_only and k != 1:
            continue
        path = folder/f"job_{k:03d}_rep{j['rep']:02d}.json"
        if path.exists() and len(json.loads(path.read_text())["results"]) == len(j["settings"]):
            continue
        job = backend.retrieve_job(j["job_id"])
        if len(j["settings"]) > 100:
            print(j["job_id"], "Over Garnet limit", job.error_message())
            continue
        status = job.status().name
        print(j["job_id"], status)
        if status != "DONE":
            if status == "ERROR":
                print(job.error_message())
            continue
        result = job.result(cancel_after_timeout=False)
        if not result.success or str(result.job_id) != j["job_id"]:
            continue
        hist = result.get_counts()
        if len(hist) != len(j["settings"]) or any(sum(h.values()) != j["shots"] for h in hist):
            print("Incomplete provider response", len(hist))
            continue
        rows = [dict(setting=i, label=exp["settings"][i]["label"], counts=h,
                     requested_shots=j["shots"], returned_shots=sum(h.values()))
                for i, h in zip(j["settings"], hist)]
        if path.exists():
            path.rename(path.with_suffix(".incomplete"))
        path.write_text(json.dumps(dict(job_id=j["job_id"], rep=j["rep"], results=rows)))
        j["status"] = "collected"
        manifest.write_text(json.dumps(exp, indent=2))


def reuse_control(exp, source):
    """Keep the original fixed-basis ID, counts and calibration provenance."""
    old = json.loads((source/"manifest.json").read_text())
    fixed = old["jobs"][1]
    data = json.loads((source/"job_001_rep00.json").read_text())
    if (fixed["status"] != "collected" or data["job_id"] != fixed["job_id"]
            or fixed["settings"] != [0, 1] or len(data["results"]) != 2
            or any(sum(r["counts"].values()) != 4096 for r in data["results"])
            or old["settings"] != exp["settings"]):
        raise ValueError("Check original control and compiled circuit fingerprints")
    exp["meta"]["control_source"] = source.as_posix()
    exp["meta"]["control_calibration"] = old["meta"]["calibration_set_id"]
    exp["meta"]["replaces"] = old["jobs"][0]["job_id"]
    exp["jobs"][-1] = fixed
    with (Path(exp["folder"])/"job_006_rep00.json").open("x") as f:
        json.dump(data, f)
    (Path(exp["folder"])/"manifest.json").write_text(json.dumps(exp, indent=2))


def report(folder, backend=None):
    exp = json.loads((folder/"manifest.json").read_text())
    mode = exp["meta"]["study"]
    if mode not in MODES or exp["backend"] != "garnet":
        raise ValueError("Wrong study")
    if mode.startswith("random") and folder.name in BATCH:
        for k, j in enumerate(exp["jobs"]):
            path = folder/f"job_{k:03d}_rep{j['rep']:02d}.json"
            if not path.exists() or len(json.loads(path.read_text())["results"]) != len(j["settings"]):
                raise ValueError("Missing random study data. Run --recover-random for the December batch.")
    elif any(j["status"] == "submitted" for j in exp["jobs"]):
        exp = collect(str(folder), backend if backend is not None else connect())
    reps, ids = {}, set()
    for k, j in enumerate(exp["jobs"]):
        if j["status"] != "collected":
            raise ValueError("Incomplete series. Inspect manifest before continuing.")
        d = json.loads((folder/f"job_{k:03d}_rep{j['rep']:02d}.json").read_text())
        if d["job_id"] != j["job_id"] or d["job_id"] in ids:
            raise ValueError("Job mismatch")
        ids.add(d["job_id"])
        data = reps.setdefault(j["rep"], {})
        for i, r in zip(j["settings"], d["results"], strict=True):
            if i in data or r["label"] != exp["settings"][i]["label"]:
                raise ValueError("Setting mismatch")
            data[i] = r["counts"]
    rows = exp["settings"]
    scores = [score(rows, [data[i] for i in range(len(rows))]) for data in reps.values()]
    result = dict(runs=scores)
    if mode in ("confirm14", "confirm15", "confirm16"):
        if len(scores) != 10 or len(ids) != 10:
            raise ValueError("Expected ten fresh jobs")
        if mode in ("confirm15", "confirm16"):
            pilot = json.loads(PILOT15.read_text())
            if (pilot["jobs"][0]["job_id"] in ids or any(j["shots"] != 4096 for j in exp["jobs"])
                    or [r["circuit_hash"] for r in rows] != [r["circuit_hash"] for r in pilot["settings"][slice(2, 4) if mode == "confirm16" else slice(0, 2)]]):
                raise ValueError("Check pilot exclusion, settings and shots")
        for key in scores[0]:
            x = [r[key]["score"] for r in scores]
            result[key] = dict(mean=mean(x), sd=stdev(x), lower95=mean(x)-sqrt(log(20)/40960))
            if mode in ("confirm15", "confirm16"):
                result[key].update(margin=(mean(x)-.5)/stdev(x) if stdev(x) else None,
                                   individual_passes=sum(r[key]["lower"] > .5 for r in scores))
    print(json.dumps(result, indent=2))
    (folder/"scores.json").write_text(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", nargs="?", choices=MODES)
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--recover-random", action="store_true")
    parser.add_argument("--collect-all", action="store_true", help="Retrieve the four archived Dec 13 studies")
    parser.add_argument("--submit", action="store_true",
                        help="Connect to the live backend and request manual submission confirmation")
    parser.add_argument("--replace-declined", action="store_true",
                        help="Replace only the refused 512-circuit arm, then collect")
    parser.add_argument("--live", action="store_true",
                        help="Live native preflight only; no submission")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if args.offline and (args.live or args.submit or args.replace_declined):
        parser.error("--offline cannot be combined with live submission/preflight flags")
    if args.recover_random:
        backend = connect()
        for name in BATCH[2:]:
            folder = Path("results/raw")/name
            recover_random(folder, backend)
            paths = [folder/f"job_{k:03d}_rep00.json" for k in range(2)]
            if all(p.exists() and len(json.loads(p.read_text())["results"]) == size
                   for p, size in zip(paths, (512, 2))):
                report(folder, backend)
        return
    if args.collect_all:
        folders = [Path("results/raw")/name for name in BATCH]
        jobs = [j for f in folders for j in json.loads((f/"manifest.json").read_text())["jobs"]]
        if len(jobs) != 15 or len({j["job_id"] for j in jobs}) != 15:
            raise ValueError("Check batch IDs")
        backend = connect() if any(j["status"] == "submitted" for j in jobs) else None
        for folder in folders:
            print(folder, flush=True)
            report(folder, backend)
        return
    if args.collect:
        return report(args.collect)
    if not args.study:
        parser.error("Choose a study")
    mode = args.study
    if args.replace_declined and not mode.startswith("random"):
        parser.error("Only random14 and random17 have an oversized arm")
    rows = build(mode)
    live = args.live or args.submit or args.replace_declined
    backend = connect() if live else mock_garnet(load_edge_benchmark())
    if live and backend.name != "garnet":
        raise ValueError("Expected Garnet")
    if args.submit and mode in ("scale15_16", "vote6", "confirm15", "confirm16"):
        for path in Path("results/raw").glob(f"garnet_{mode}_*/manifest.json"):
            if any(j["status"] != "planned" for j in json.loads(path.read_text())["jobs"]):
                print("Existing study. Collection only.", path.parent)
                return report(path.parent, backend)
    if args.replace_declined:
        source = Path("results/raw")/BATCH[2 if mode == "random14" else 3]
        marker = source/"replacement.json"
        if marker.exists():
            return report(Path(json.loads(marker.read_text())["folder"]), backend)
        if not (source/"job_001_rep00.json").exists():
            recover_random(source, backend, control_only=True)
        if not (source/"job_001_rep00.json").exists():
            raise SystemExit("No complete fixed control. No submission.")
        initial = source/"job_000_rep00.json"
        if initial.exists() and json.loads(initial.read_text())["results"]:
            raise SystemExit("Existing random results. No submission.")
    with contextlib.redirect_stdout(io.StringIO()):
        exp, circuits = prepare("garnet_"+mode, rows, backend, initial_layout=PATH,
            root="results/raw" if args.submit or args.replace_declined else "results/simulated",
            transpile_options=dict(num_processes=1, seed_transpiler=42, routing_method="none"),
            meta=dict(study=mode, calibration_set_id=str(getattr(backend, "_calibration_set_id", None)),
                      primary={"confirm14": "base14_half", "scale15_16": "alt15_half",
                               "confirm15": "alt15_half", "confirm16": "alt16_half"}.get(mode, "exploratory")))
    check(exp, circuits)
    if live and mode in ("confirm14", "confirm15", "confirm16"):
        pilot = json.loads((PILOT if mode == "confirm14" else PILOT15).read_text())
        if [r["circuit_hash"] for r in exp["settings"]] != [r["circuit_hash"] for r in pilot["settings"][slice(2, 4) if mode == "confirm16" else slice(0, 2)]]:
            raise ValueError("Compilation differs from pilot")
    plan(exp, n_reps=10 if mode in ("confirm14", "confirm15", "confirm16") else 1, max_circuits_per_job=100)
    print("Folder", exp["folder"])
    if args.replace_declined:
        reuse_control(exp, source)
        print("Fixed control reused. Only 6 new jobs, 8192 shots total.")
        if input("Verify original random job was declined. Type SUBMIT to spend credits: ").strip() != "SUBMIT":
            return
        with marker.open("x") as f:
            json.dump(dict(folder=exp["folder"]), f)
        submit_and_collect(exp, circuits, backend)
        return report(Path(exp["folder"]), backend)
    if not live:
        from qiskit_aer import AerSimulator
        sim = AerSimulator(method="stabilizer", max_parallel_threads=4)
        counts = []
        for shots in sorted({s["shots"] for s in rows}, reverse=True):
            cs = [s["circuit"] for s in rows if s["shots"] == shots]
            counts.extend(sim.run(cs, shots=shots, seed_simulator=123).result().get_counts())
        if any(r["score"] != 1 for r in score(rows, counts).values()):
            raise ValueError("Ideal simulation failed")
        print("Ideal simulation passed")
    if args.submit and input("Type SUBMIT to spend Garnet credits: ").strip() == "SUBMIT":
        submit_and_collect(exp, circuits, backend)
        if mode in ("scale15_16", "vote6", "confirm15", "confirm16"):
            report(Path(exp["folder"]), backend)


if __name__ == "__main__":
    main()
