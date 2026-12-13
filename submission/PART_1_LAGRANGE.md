# Part 1 — LAGRANGE Spark (30%)

> **13 December 2026** · Integrated baseline `866a4ba` includes PRs #5, #8 and #9. Pending review and form submission.

## Required task

Prepare at least two qualitatively distinct states entangled on all five qubits, certify genuine five-partite entanglement for each, and optimize preparation for the star topology. Provide a notebook link and an Excel/CSV table with the organizer's fields.

| State | Method | Mean | Threshold | Sample SD | Margin | Raw / processed | Optimization |
|---|---|---:|---:|---:|---:|---|---|
| GHZ-5 | Two-setting stabilizer witness | 0.72861328125 | 0.5 | 0.01203503 | 18.99566 | Raw | Central QB3 star, four native CZ gates |
| Cluster-5 | Two-color stabilizer witness | 0.58359375 | 0.5 | 0.01707790 | 4.89485 | Raw | Routed star, six native CZ gates, logical readout remapping |

Both have ten distinct collected jobs (pilot plus nine follow-ups per state). GHZ uses 20,480 shots; Cluster uses 40,960. Pooled one-sided 95% lower bounds are 0.701771 and 0.571499. GHZ and linear cluster are distinct state families; the cluster has a different bipartite Schmidt rank across an appropriate cut.

**Evidence:** [Combined CSV](part1.csv) · [Unified notebook](part1.ipynb) · [Cluster-5 per-run CSV](../results/processed/lagrange/cluster5_runs.csv) · [Offline cluster audit](../src/cluster5_audit.py) · [Cluster regression tests](../tests/test_cluster5_audit.py) · [GHZ certification](../docs/research/GHZ_CERTIFICATION.md) · [GHZ reproduction notebook](../notebooks/ghz_submission_reproduction.ipynb).

## Scoring roadmap

| Level | Requirement | Evidence status |
|---|---|---|
| 3 | Two distinct types certified; error bars and raw results | Recorded; review pilot inclusion and provenance |
| 4 | Level 3 plus a difficult third state OR a tomography cross-check, reported as a table entry | One job submitted, pending collection |
| 5 | Level 4 plus device-independent proof OR experimentally identify the main error source and report per entry under optimizations | Not completed |

The [tomography protocol](../results/processed/ghz/GHZ5_TOMOGRAPHY.md) and [512-shot execution manifest](../results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) retain 243 settings and 124,416 shots, in one submitted job. Its one-sided confidence penalty is 0.03023615. The default billing project, personal queue and budget were confirmed by the operator. Project-wide history was unavailable and the operator accepted that residual duplication risk. The general ten-run reporting rule warrants clarification for a tomography table entry; do not assume one job guarantees Level 4.

Pilot selection and missing hardware provenance are described in [Limitations](LIMITATIONS.md). Final grading belongs to the organizers.
