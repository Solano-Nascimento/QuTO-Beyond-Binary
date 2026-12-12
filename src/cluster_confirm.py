"""Confirm the archived Emerald cluster-20 protocol in ten fresh jobs."""
import argparse
from datetime import datetime, timezone
from getpass import getpass
import json
from math import log, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

from src.cluster_pilot import prepare, submit_one
from src.cluster_two import estimate

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1"
DEST = ROOT / "results/raw/cluster_confirmation/emerald20_v1"
RUNS = 10
SHOTS = 4096


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def protocol():
    source = read(PILOT / "plan.json")
    ref = source["experiments"][1]
    if (len(ref["layout"]) != 20 or source["shots"] != SHOTS
            or source["snapshot"] != source["live_calibration"]
            or ref["cz_order"] != "even_then_odd"):
        raise ValueError("Check pilot provenance")
    return dict(**ref, snapshot=source["snapshot"], live_calibration=source["snapshot"],
                target="emerald", backend="emerald", shots=SHOTS, total_shots=2*SHOTS)


def audit(folder, ref):
    """Refuse to retry an ambiguous submission. Recompute from raw data."""
    scores = []
    seen = {read(PILOT / "job.json")["job_id"]}
    for index in range(1, RUNS+1):
        run = folder / f"run_{index:02}"
        if not run.exists():
            continue
        if (index != len(scores)+1 or (run/"failure.json").exists()
                or not all((run/f"{name}.json").exists() for name in ("plan","job","raw","estimate"))):
            raise RuntimeError(f"Partial run or gap at {run}. Check dashboard before retrying.")
        plan = read(run/"plan.json")
        job = read(run/"job.json")["job_id"]
        raw = read(run/"raw.json")
        if (not job or job in seen or any(plan.get(k) != v for k,v in ref.items())
                or raw["calibration_ids"] != [ref["snapshot"]]*2):
            raise ValueError(f"Duplicate ID or protocol mismatch at {run}")
        seen.add(job)
        e = estimate(*raw["counts"], 20)
        if e.shots != (SHOTS, SHOTS) or e.score != read(run/"estimate.json")["score"]:
            raise ValueError(f"Invalid record at {run}")
        scores.append(e.score)
    return scores


def summarize(scores):
    if len(scores) != RUNS:
        raise ValueError("Need ten fresh completed jobs")
    mu, sd = mean(scores), stdev(scores)
    return dict(n_jobs=len(scores), scores=scores, mean=mu, sample_sd=sd,
                margin=(mu-.5)/sd if sd else None,
                pooled_lower95=mu-sqrt(log(20)/(SHOTS*RUNS)))


def execute(backend, circuits, ref, folder, *, approved=False):
    if not approved:
        raise RuntimeError("Explicit confirmation required")
    scores = audit(folder, ref)
    for index in range(len(scores)+1, RUNS+1):
        plan = dict(ref, created_utc=datetime.now(timezone.utc).isoformat())
        bound = submit_one(backend, circuits, plan, folder/f"run_{index:02}", execute=True)
        scores = audit(folder, ref)
        print(f"{index}/{RUNS} score={bound.score:.6f} lower95={bound.lower95:.6f}", flush=True)
    summary = summarize(scores)
    with (folder/"summary.json").open("x", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Check live metadata and compilation")
    parser.add_argument("--submit", action="store_true", help="Prompt for confirmation of paid jobs")
    args = parser.parse_args()
    ref = protocol()
    scores = audit(DEST, ref)
    remaining = RUNS-len(scores)
    print("Fixed path", ref["layout"])
    print(f"{remaining} jobs remaining, 2 circuits each, {SHOTS} shots each, {remaining*2*SHOTS} shots total")
    if not remaining:
        print(summarize(scores))
        return
    if args.submit and not args.live:
        parser.error("--submit requires --live")
    if not args.live:
        print("Offline review only. No jobs submitted.")
        return
    if not sys.stdin.isatty():
        parser.error("Use an interactive terminal.")
    from iqm.qiskit_iqm import IQMProvider
    token = getpass("IQM token (hidden): ").strip()
    if not token:
        parser.error("Empty token")
    provider = IQMProvider("https://resonance.iqm.tech", quantum_computer="emerald", token=token)
    current = provider.get_backend().client.get_dynamic_quantum_architecture(None).calibration_set_id
    if str(current) != ref["snapshot"]:
        parser.error("Calibration changed. Review a new protocol before spending credits.")
    backend = provider.get_backend(calibration_set_id=current)
    circuits, compiled = prepare(backend, ref["layout"], parallel=True)
    if str(backend.name) != "emerald" or any(ref[k] != v for k,v in compiled.items()):
        parser.error("Native compilation differs from the pilot. Review before continuing.")
    print("Pilot preparation, layout, metrics and calibration matched.")
    if not args.submit:
        return
    phrase = f"CONFIRM {remaining} JOBS"
    if input(f"Check dashboard and budget. Type {phrase} to spend credits: ") != phrase:
        print("Cancelled.")
        return
    print(execute(backend, circuits, ref, DEST, approved=True))


if __name__ == "__main__":
    main()
