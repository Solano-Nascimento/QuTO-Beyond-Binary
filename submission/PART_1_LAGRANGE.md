# Part 1 — LAGRANGE Spark (30%)

> **Submission preparation snapshot — 13 December 2026.** Review draft, not a submitted Google Form. Integration baseline: `dc49915`. GHZ evidence awaiting [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) is linked to immutable commit `ccc6d5c`. Original files remain unchanged.

## Required task

Prepare at least two qualitatively distinct states entangled on all five qubits, certify genuine five-partite entanglement for each, and optimize preparation for the star topology. Provide a notebook link and an Excel/CSV table with the organizer's fields.

| State | Method | Mean | Threshold | Sample SD | Margin | Raw / processed | Optimization |
|---|---|---:|---:|---:|---:|---|---|
| GHZ-5 | Two-setting stabilizer witness | 0.72861328125 | 0.5 | 0.01203503 | 18.99566 | Raw | Central QB3 star, four native CZ gates |
| Cluster-5 | Two-color stabilizer witness | 0.58359375 | 0.5 | 0.01707790 | 4.89485 | Raw | Routed star, six native CZ gates, logical readout remapping |

Both have ten distinct collected jobs (pilot plus nine follow-ups per state). GHZ uses 20,480 shots; Cluster uses 40,960. Pooled one-sided 95% lower bounds are 0.701771 and 0.571499. GHZ and linear cluster are distinct state families; the cluster has a different bipartite Schmidt rank across an appropriate cut.

**Evidence:** [Part 1 draft CSV](../results/processed/lagrange/part1_draft.csv) · [Cluster-5 per-run CSV](../results/processed/lagrange/cluster5_runs.csv) · [Offline cluster audit](../src/cluster5_audit.py) · [Cluster regression tests](../tests/test_cluster5_audit.py) · [GHZ certification](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/GHZ_CERTIFICATION.md) · [GHZ reproduction notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb).

## Scoring roadmap

| Level | Requirement | Evidence status |
|---|---|---|
| 3 | Two distinct types certified; error bars and raw results | Recorded; review pilot inclusion and provenance |
| 4 | Level 3 plus a difficult third state OR a tomography cross-check, reported as a table entry | Tomography prepared, no experimental cross-check yet |
| 5 | Level 4 plus device-independent proof OR experimentally identify the main error source and report per entry under optimizations | Not completed |

The [tomography protocol](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ5_TOMOGRAPHY.md) and [512-shot execution manifest](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) retain 243 settings and 124,416 shots, with one job planned. Its one-sided confidence penalty is 0.03023615. Budget, queue and calibration must be checked before execution. The general ten-run reporting rule warrants clarification for a tomography table entry; do not assume one job guarantees Level 4.

Pilot selection and missing hardware provenance are described in [Limitations](LIMITATIONS.md). Final grading belongs to the organizers.
