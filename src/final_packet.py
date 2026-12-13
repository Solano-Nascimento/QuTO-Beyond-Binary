"""Refresh the data-only archive locally. Never connect to a backend."""
import csv
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

RAW = Path("results/raw")
OUT = Path("submission/final_review")


def main():
    dirs = [RAW / ("emerald_screen_" + m + "_v1")
            for m in ("scale", "ghz", "random22", "grids", "neighbors", "dd")]
    dirs.extend(RAW / name for name in (
        "garnet_cluster12_family_20261213-100109",
        "garnet_confirm_cluster12_20261213-101407",
        "garnet_mermin678_20261213-104922"))
    extra = RAW / "emerald_screen_confirm22_v1"
    if (extra/"scores.json").exists():
        from src.hardware.emerald_screen import audit
        audit(extra)
        dirs.append(extra)
    ledger = []
    files = []
    for folder in dirs:
        files.extend([folder/"manifest.json", folder/"scores.json"])
        if folder.name.startswith("emerald"):
            paths = sorted(folder.glob("job_*/raw.json"))
            for path in paths:
                files.extend([path.parent/"intent.json", path.parent/"job.json"])
        else:
            paths = sorted(folder.glob("job_*.json"))
        files.extend(paths)
        for path in paths:
            data = json.loads(path.read_text(encoding="utf-8"))
            counts = data["counts"] if "counts" in data else [r["counts"] for r in data["results"]]
            ledger.append([folder.name, data["job_id"], len(counts),
                           sum(sum(h.values()) for h in counts), path.as_posix()])
    total = sum(row[3] for row in ledger)
    if extra in dirs:
        files.append(extra/"confirmation.csv")
    assert len(ledger) == len({row[1] for row in ledger}) == (57 if extra in dirs else 47)
    assert total == (1195520 if extra in dirs else 1187840)
    with (OUT/"jobs.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Series", "Job ID", "Circuits", "Shots", "Source"])
        writer.writerows(ledger)
    files.extend(p for p in OUT.iterdir() if p.suffix in (".csv", ".md", ".svg", ".png"))
    files.extend(Path("results/processed/cluster_diagnostics").glob("emerald*.csv"))
    files.extend(Path("docs/research")/name for name in
                 ("CLUSTER_FLEXIBILITY.md", "CLUSTER_PACKING.md", "EMERALD_21_22_AUDIT.md"))
    files.extend([Path("src/final_cluster_audit.py"), Path("src/final_materials.py")])
    archive = Path("submission/FINAL_RESULTS.zip")
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for path in sorted(files):
            if path.suffix == ".json" and any(key in path.read_bytes().lower()
                                               for key in (b'"token"', b'bearer ', b'"access_token"')):
                raise ValueError(path)
            z.write(path)
    with ZipFile(archive) as z:
        assert z.testzip() is None
    print(archive, len(ledger), total, archive.stat().st_size)


if __name__ == "__main__":
    main()
