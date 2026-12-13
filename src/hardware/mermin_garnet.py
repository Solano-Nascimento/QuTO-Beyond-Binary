"""Manual conditional Mermin scan. Default dry run. No device independence claim."""
import argparse
import contextlib
import io
import json
from pathlib import Path

from qiskit import QuantumCircuit
from src.hardware.cluster_garnet import connect
from src.hardware.preflight import load_edge_benchmark, mock_garnet
from src.hardware.runner_v2 import collect, plan, prepare, submit_and_collect
from src.stretch_studies import mermin, mermin_score

NAME = "garnet_mermin678"
ROOT = Path("results/raw")


def settings():
    rows = []
    for n in (6,7,8):
        group, group_rows = mermin(n)
        for row in group_rows:
            c = QuantumCircuit(20,n,name=row["label"])
            c.compose(row["circuit"],qubits=group,inplace=True)
            row.update(circuit=c)
            row["info"].update(path=group)
            rows.append(row)
    return rows


def check(exp):
    hashes = {}
    for r, ref in zip(exp["settings"],settings(),strict=True):
        n = len(ref["label"])
        if (r["label"]!=ref["label"] or r["info"]!=ref["info"] or r["shots"]!=256
                or r["cz"]!=n-1 or r["extra_cz_from_routing"]
                or [x["physical"] for x in r["clbit_to_physical"]]!=r["info"]["path"]
                or hashes.setdefault(n,r["prep_hash"])!=r["prep_hash"]):
            raise ValueError("Check settings, preparation and wiring")


def report(folder, backend=None):
    exp = json.loads((folder/"manifest.json").read_text())
    check(exp)
    if exp["backend"]!="garnet" or len(exp["jobs"])!=3:
        raise ValueError("Check pilot")
    if any(j["status"]=="submitted" for j in exp["jobs"]):
        exp = collect(str(folder),backend or connect())
    counts, ids = {},set()
    for k,j in enumerate(exp["jobs"]):
        if j["status"]!="collected" or j["job_id"] in ids:
            raise ValueError("Check existing job IDs before continuing")
        data = json.loads((folder/f"job_{k:03d}_rep00.json").read_text())
        if data["job_id"]!=j["job_id"]:
            raise ValueError("Job mismatch")
        ids.add(j["job_id"])
        for i,r in zip(j["settings"],data["results"],strict=True):
            if i in counts or r["setting"]!=i or r["label"]!=exp["settings"][i]["label"]:
                raise ValueError("Order mismatch")
            counts[i]=r["counts"]
    result = {}
    for n in (6,7,8):
        indices = [i for i,r in enumerate(exp["settings"]) if len(r["label"])==n]
        result[n] = mermin_score([exp["settings"][i] for i in indices],[counts[i] for i in indices])
    print("Conditional scores only",result)
    (folder/"scores.json").write_text(json.dumps(result,indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--collect",type=Path)
    for name in ("submit","live","offline"):
        mode.add_argument("--"+name,action="store_true")
    args = parser.parse_args()
    if args.collect:
        return report(args.collect)
    if args.submit:
        for path in ROOT.glob(NAME+"_*/manifest.json"):
            if any(j["status"]!="planned" for j in json.loads(path.read_text())["jobs"]):
                return report(path.parent)
    live = args.live or args.submit
    backend = connect() if live else mock_garnet(load_edge_benchmark())
    if live and backend.name!="garnet":
        raise ValueError("Wrong backend")
    with contextlib.redirect_stdout(io.StringIO()):
        exp, native = prepare(NAME,settings(),backend,initial_layout=list(range(20)),
            root=str(ROOT) if args.submit else "results/simulated",
            meta=dict(calibration_set_id=str(getattr(backend,"_calibration_set_id",None)),
                      role="conditional Mermin pilot"),
            transpile_options=dict(num_processes=1,seed_transpiler=42,routing_method="none"))
    check(exp)
    plan(exp,n_reps=1,max_circuits_per_job=96)
    print(exp["folder"])
    if args.submit and input("Type SUBMIT for three Garnet jobs, 57344 shots: ").strip()=="SUBMIT":
        submit_and_collect(exp,native,backend)
        report(Path(exp["folder"]),backend)


if __name__=="__main__":
    main()
