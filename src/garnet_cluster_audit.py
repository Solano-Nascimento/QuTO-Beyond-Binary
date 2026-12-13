"""Offline-only checks for Solano's archived Garnet scaling experiments."""
from src.cluster_confirm import ROOT, read, summarize
from src.hardware.garnet_study import score

ARCHIVES = {15: "garnet_confirm15_20261213-051104", 16: "garnet_confirm16_20261213-051420",
            "screen": "garnet_scale15_16_17_20261213-053253"}


def audit(key):
    folder = ROOT/"results/raw"/ARCHIVES[key]
    manifest = read(folder/"manifest.json")
    report = read(folder/"scores.json")
    settings = manifest["settings"]
    screen = key == "screen"
    sizes = [15,16,17] if screen else [key]
    expected = 1 if screen else 10
    if (manifest["backend"] != "garnet" or len(manifest["jobs"]) != expected
            or manifest["meta"]["calibration_set_id"] != "07812df3-2b4e-485c-869d-c38f5e4afb33"
            or len(settings) != 2*len(sizes)):
        raise ValueError("Unexpected Garnet protocol")
    for pos,s in enumerate(settings):
        n = sizes[pos//2]
        path = s["info"]["path"]
        if (len(set(path)) != n or len(path) != n or s["info"]["layers"] != 2
                or s["shots"] != 4096 or s["cz"] != n-1 or s["extra_cz_from_routing"]
                or s["depth"] != 5 or not s["circuit_hash"] or not s["prep_hash"]
                or s["prep_hash"] != settings[pos^1]["prep_hash"]
                or path != settings[pos^1]["info"]["path"]
                or s["clbit_to_physical"] != [dict(clbit=i,physical=q) for i,q in enumerate(path)]):
            raise ValueError("Invalid path, wiring or preparation")
    ids, runs = [], []
    for i,job in enumerate(manifest["jobs"]):
        raw = read(folder/f"job_{i:03d}_rep{i:02d}.json")
        if (job["status"]!="collected" or job["rep"]!=i or raw["rep"]!=i
                or not job["job_id"] or raw["job_id"]!=job["job_id"] or raw["job_id"] in ids
                or job["settings"]!=list(range(len(settings))) or job["shots"]!=4096):
            raise ValueError("Job mismatch")
        ids.append(raw["job_id"])
        counts = []
        for j,(s,r) in enumerate(zip(settings,raw["results"],strict=True)):
            if (r["setting"]!=j or r["label"]!=s["label"] or r["requested_shots"]!=4096
                    or r["returned_shots"]!=4096 or sum(r["counts"].values())!=4096):
                raise ValueError("Incomplete color measurement")
            counts.append(r["counts"])
        runs.append(score(settings,counts))
    if runs != report["runs"]:
        raise ValueError("Raw scores disagree with report")
    if screen:
        return ids,runs[0]
    primary = f"alt{key}_half"
    if manifest["meta"]["primary"] != primary:
        raise ValueError("Unexpected primary")
    stats = summarize([row[primary]["score"] for row in runs])
    if stats["pooled_lower95"] != report[primary]["lower95"]:
        raise ValueError("Inconsistent confidence limit")
    return ids,stats
