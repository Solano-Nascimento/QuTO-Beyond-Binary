"""Read-only validation of Bekzhan's archived Garnet GHZ-14 series.

Loads the raw files from the pinned team commit; it neither copies raw counts
nor connects to IQM. Solano's existing estimator supplies every witness score.
"""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from pathlib import Path
from statistics import mean, stdev

from src.ghz_filter import estimate, plan

ROOT = Path(__file__).resolve().parents[1]
SOURCE_COMMIT = "83529eeeb8feeb7d10d8eb6f7cbca38855caba4c"
PILOT = "results/raw/ghz14_garnet_modular_pilot_20261213-024606/"
FOLLOWUPS = "results/raw/ghz14_garnet_modular_9reps_20261213-030301/"
DRYRUN = "results/raw/DRYRUN_ghz14_garnet_modular_pilot_20261213-024041/"
ORDER = ("Z",) + tuple(f"E{j}" for j in range(14))


def _read(folder: str, filename: str) -> dict:
    local = ROOT / folder / filename
    if local.is_file():
        return json.loads(local.read_text())
    raw = subprocess.check_output(
        ["git", "show", f"{SOURCE_COMMIT}:{folder}{filename}"], cwd=ROOT
    )
    return json.loads(raw)


def _section(runs: list[dict]) -> dict:
    scores = [run["estimate"].score for run in runs]
    pooled_counts = [dict(sum((Counter(run["counts"][i]) for run in runs), Counter()))
                     for i in range(len(ORDER))]
    pooled = estimate(pooled_counts, 14, 14, alpha=.05,
                      logical_to_classical=range(14))
    average, sd = mean(scores), stdev(scores)
    return {
        "runs": len(runs), "shots": sum(sum(run["estimate"].shots) for run in runs),
        "mean_score": average, "sample_sd_score": sd,
        "absolute_margin_above_half": average - .5,
        "standardized_margin": (average - .5) / sd if sd else None,
        "pooled_p_z": pooled.p_z, "pooled_score": pooled.score,
        "pooled_direct_95pct_penalty": pooled.penalty,
        "pooled_direct_95pct_lower": pooled.lower,
        "certified_runs": sum(run["estimate"].lower > .5 for run in runs),
    }


def audit() -> dict:
    """Check every raw result against the frozen manifest, then summarize."""
    reference = _read(DRYRUN, "manifest.json")
    manifests = []
    runs = []
    job_ids = []
    weights, settings = plan(14, 14)
    for folder, expected_reps in ((PILOT, 1), (FOLLOWUPS, 9)):
        manifest = _read(folder, "manifest.json")
        ordered = _read(folder, "ordered_counts.json")
        if (manifest["backend"] != "garnet" or
                manifest["meta"]["n"] != 14 or manifest["meta"]["k"] != 14 or
                manifest["meta"]["shots"] != {"Z": 2732, "E": 390} or
                not manifest["same_preparation_prefix"] or
                ordered["labels"] != list(ORDER) or
                len(ordered["repetitions"]) != expected_reps or
                len(manifest["settings"]) != 15 or
                len(manifest["jobs"]) != 2 * expected_reps):
            raise ValueError(f"Incomplete GHZ-14 protocol in {folder}")
        for key in ("initial_layout",):
            if manifest[key] != reference[key]:
                raise ValueError(f"Different {key} in {folder}")
        for key in ("tree", "calibration_set_id"):
            if manifest["meta"][key] != reference["meta"][key]:
                raise ValueError(f"Different {key} in {folder}")
        for index, (row, setting, frozen) in enumerate(zip(
                manifest["settings"], settings, reference["settings"], strict=True)):
            shots = 2732 if index == 0 else 390
            wiring = list(enumerate(manifest["initial_layout"]))
            if (row["label"] != setting.name or row["shots"] != shots or
                    row["info"]["k"] != 14 or row["info"]["weights"] != list(weights) or
                    row["info"]["sign"] != setting.sign or
                    len(row["info"]["angles"]) != len(setting.angles) or
                    any(abs(a-b) > 1e-12 for a, b in zip(
                        row["info"]["angles"], setting.angles)) or
                    row["cz"] != 13 or row["logical_2q"] != 13 or
                    row["extra_cz_from_routing"] != 0 or
                    row["depth"] != (11 if index == 0 else 12) or
                    row["virtual_to_physical"] != manifest["initial_layout"] or
                    [(wire["clbit"], wire["physical"])
                     for wire in row["clbit_to_physical"]] != wiring or
                    row["prep_hash"] != frozen["prep_hash"] or
                    row["circuit_hash"] != frozen["circuit_hash"]):
                raise ValueError(f"Setting {setting.name} differs from dry run")
        if len({row["prep_hash"] for row in manifest["settings"]}) != 1:
            raise ValueError("Preparation fingerprints differ across settings")
        per_rep_jobs: dict[int, list[str]] = {i: [] for i in range(expected_reps)}
        per_rep_settings: dict[int, list[int]] = {i: [] for i in range(expected_reps)}
        for index, job in enumerate(manifest["jobs"]):
            rep = job["rep"]
            if job["status"] != "collected" or rep not in per_rep_jobs:
                raise ValueError("Missing or incomplete job")
            item = _read(folder, f"job_{index:03d}_rep{rep:02d}.json")
            if (item["job_id"] != job["job_id"] or item["rep"] != rep or
                    len(item["results"]) != len(job["settings"])):
                raise ValueError("Job record differs from manifest")
            per_rep_jobs[rep].append(job["job_id"])
            job_ids.append(job["job_id"])
            for result in item["results"]:
                setting_index = result["setting"]
                shots = 2732 if setting_index == 0 else 390
                if (setting_index not in job["settings"] or
                        result["label"] != ORDER[setting_index] or
                        result["requested_shots"] != shots or
                        result["returned_shots"] != shots or
                        sum(result["counts"].values()) != shots or
                        result["counts"] != ordered["repetitions"][str(rep)][setting_index]):
                    raise ValueError("Incomplete or unmatched measurement counts")
                per_rep_settings[rep].append(setting_index)
        for rep in range(expected_reps):
            if len(per_rep_jobs[rep]) != 2 or sorted(per_rep_settings[rep]) != list(range(15)):
                raise ValueError("Repetition is missing a job or setting")
            counts = ordered["repetitions"][str(rep)]
            witness = estimate(counts, 14, 14, alpha=.05,
                               logical_to_classical=range(14))
            if sum(witness.shots) != 8192:
                raise ValueError("Repetition has the wrong total shots")
            runs.append({"source_archive": folder.rstrip("/"), "source_rep": rep,
                         "job_ids": per_rep_jobs[rep], "counts": counts,
                         "estimate": witness})
        manifests.append(manifest)
    if len(runs) != 10 or len(job_ids) != 20 or len(set(job_ids)) != 20:
        raise ValueError("Missing or duplicate GHZ-14 jobs")
    return {
        "data_origin": "archived_hardware_counts_only", "source_commit": SOURCE_COMMIT,
        "n_qubits": 14, "k": 14, "ordered_settings": list(ORDER),
        "physical_layout_indices": manifests[0]["initial_layout"],
        "calibration_set_id": manifests[0]["meta"]["calibration_set_id"],
        "preparation_fingerprint": manifests[0]["settings"][0]["prep_hash"],
        "circuit_fingerprints": {row["label"]: row["circuit_hash"]
                                 for row in manifests[0]["settings"]},
        "per_job_result_calibration_available": False,
        "fingerprint_scope": "manifest and dry-run consistency; no raw QPY or provider payload archived",
        "job_ids": job_ids,
        "ten_runs": _section(runs), "nine_followups_only": _section(runs[1:]),
        "runs": [{"sequence": index+1, "source_archive": run["source_archive"],
                  "source_rep": run["source_rep"], "job_ids": run["job_ids"],
                  "p_z": run["estimate"].p_z,
                  "coherence_filter": run["estimate"].coherence_filter,
                  "residue_correction_d": run["estimate"].residue,
                  "score": run["estimate"].score,
                  "direct_95pct_penalty": run["estimate"].penalty,
                  "direct_95pct_lower": run["estimate"].lower,
                  "certified": run["estimate"].lower > .5}
                 for index, run in enumerate(runs)],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
