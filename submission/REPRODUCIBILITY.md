# Reproducing the results offline

The GHZ-13 mock can replay archived QPY for floating-point roundoff. It compares instructions, operands and angles, verifies the QPY hash and rechecks native fingerprints. Live checks retain the original strict comparison.

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

Use a complete local clone, from the repository root, and the team Python 3.12 environment. Existing team documents report Qiskit 2.1.2, Aer 0.17.2, IQM adapter, NumPy, pandas and pytest; adapter versions differ across environments. Consult [environment notes](../docs/team/TEAM_HANDOFF.md) and [cluster setup](../docs/research/README_CLUSTER.md). A locked dependency file is not supplied in this proposal.

Only run explicitly offline commands and analysis notebooks. Some historical notebooks or command-line scripts submit live hardware jobs; do not execute all cells indiscriminately. No credentials are needed to analyze archived counts. Never commit token files or .env.

## LAGRANGE

From the repository root:

```bash
python -m src.cluster5_audit
python -m pytest -q tests/test_cluster5_audit.py tests/test_cluster_two.py
```

The audit regenerates the derived Part 1 and per-job cluster CSVs in the local working copy. To inspect without rewriting tracked outputs, use a disposable clone or read the archived CSVs. These commands do not submit QPU jobs.

Evidence: [Part 1 draft](../results/processed/lagrange/part1_draft.csv), [audit code](../src/cluster5_audit.py), [GHZ offline notebook (PR #5)](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb).

## Resonance

Use the [GHZ archive reproduction notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) in a complete GHZ branch or after team-approved integration. Its GHZ-14 audit reads team archives locally or falls back to a pinned Git commit; a shallow clone or a ZIP lacking those archives can fail. The notebook has recorded successful execution outputs; this documentation proposal does not rerun it.

Run `python -m src.submission_tables` to regenerate both CSVs from the original archives. Then run [Part 1](../notebooks/part1_lagrange.ipynb) and [Part 2](../notebooks/part2_resonance.ipynb) in fresh kernels. Each notebook compares every exported field and lists the job IDs. Use the complete repository with Python 3.12, Qiskit, Aer, iqm-client, NumPy, pandas, Matplotlib and Jupyter. The analysis uses no calibration download or provider credentials.

Further references: [tomography protocol](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ5_TOMOGRAPHY.md), [offline tomography notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz5_tomography.ipynb) (synthetic validation only), [GHZ workflow](../docs/research/README_GHZ.md), [cluster workflow](../docs/research/README_CLUSTER.md), and [Experiment index](../docs/EXPERIMENT_INDEX.md).
