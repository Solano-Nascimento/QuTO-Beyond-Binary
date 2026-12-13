# Reproducing the results offline

> **13 December 2026** · Integrated baseline `866a4ba` includes PRs #5, #8 and #9. Pending review and form submission.

Use a complete local clone, from the repository root, and the team Python 3.12 environment. Existing team documents report Qiskit 2.1.2, Aer 0.17.2, IQM adapter, NumPy, pandas and pytest; adapter versions differ across environments. Consult [environment notes](../docs/team/TEAM_HANDOFF.md) and [cluster setup](../docs/research/README_CLUSTER.md). A locked dependency file is not supplied in this proposal.

Only run explicitly offline commands and analysis notebooks. Some historical notebooks or command-line scripts submit live hardware jobs; do not execute all cells indiscriminately. No credentials are needed to analyze archived counts. Never commit token files or .env.

## LAGRANGE

From the repository root:

```bash
python -m src.cluster5_audit
python -m pytest -q tests/test_cluster5_audit.py tests/test_cluster_two.py
```

The audit regenerates the derived Part 1 and per-job cluster CSVs in the local working copy. To inspect without rewriting tracked outputs, use a disposable clone or read the archived CSVs. These commands do not submit QPU jobs.

Evidence: [Part 1 draft](../results/processed/lagrange/part1_draft.csv), [audit code](../src/cluster5_audit.py), [GHZ offline notebook (PR #5)](../notebooks/ghz_submission_reproduction.ipynb).

## Resonance

Use the [GHZ archive reproduction notebook](../notebooks/ghz_submission_reproduction.ipynb) in this checkout. Its GHZ-14 audit reads team archives locally or falls back to a pinned Git commit; a shallow clone or a ZIP lacking those archives can fail. The notebook has recorded successful execution outputs; both combined notebooks run it offline.

For Emerald Cluster-20, use [cluster confirmation module](../src/cluster_confirm.py) and [tests](../tests/test_cluster_confirm.py) with the [raw archive](../results/raw/cluster_confirmation/emerald20_v1). Inspect the module's offline path; do not pass live/submit flags. Run [Part 1](part1.ipynb) and [Part 2](part2.ipynb) from this directory or the repository root. Both verify the combined CSV rows against raw counts.

Further references: [tomography protocol](../results/processed/ghz/GHZ5_TOMOGRAPHY.md), [offline tomography notebook](../notebooks/ghz5_tomography.ipynb) (synthetic validation only), [GHZ workflow](../docs/research/README_GHZ.md), [cluster workflow](../docs/research/README_CLUSTER.md), and [Experiment index](../docs/EXPERIMENT_INDEX.md).
