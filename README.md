# Beyond Binary

**Scalable multipartite entanglement certification on IQM quantum computers**  
QuTO Hackathon 2026 · IQM Challenge — Witness My Entanglement!

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

## Overview

We prepare GHZ and linear cluster states, certify genuine multipartite entanglement using fidelity witnesses, and adapt circuits to the connectivity of LAGRANGE Spark, IQM Garnet and IQM Emerald. We distinguish measured hardware results from exploratory pilots, simulations and planned experiments.

**20 genuinely entangled qubits** (largest reported confirmation series, Cluster-20) · **14-qubit GHZ** · **70 repetitions / 1,571,840 shots** across seven reported confirmation series.

[Dedicated Mermin test](submission/MERMIN.md) · Ten additional jobs and 81,920 shots, outside the fidelity totals. Mean 12.10625, SD 0.14267, pooled 95% lower 11.96942 versus 8√2. Six QB5 context flags undermine the local-measurement assumption. No unrestricted DI claim.

## Main experimental results

| State | Backend | Runs | Mean score | Sample SD | Pooled one-sided 95% lower bound |
|---|---|---:|---:|---:|---:|
| GHZ-5 | LAGRANGE | 10 | 0.728613 | 0.012035 | 0.701771 |
| GHZ-5 tomography | LAGRANGE | 10 | 0.794298 | 0.005147 | 0.784736 |
| Cluster-5 | LAGRANGE | 10 | 0.583594 | 0.017078 | 0.571499 |
| GHZ-10 | Garnet | 10 | 0.597656 | 0.015094 | 0.570814 |
| GHZ-13 | Garnet | 10 | 0.601331 | 0.010014 | 0.594917 |
| GHZ-14 | Garnet | 10 | 0.568762 | 0.011780 | 0.562348 |
| Cluster-20 | Emerald | 10 | 0.546411 | 0.013971 | 0.537859 |

All seven series use raw counts without post-selection or readout mitigation. Each pooled lower bound exceeds 0.5 under trusted-measurement, common-preparation and sampling assumptions. Pooled certification does not mean every individual run passed; Cluster-20 retained its individually inconclusive run. Pilot inclusion and incomplete hardware provenance are documented in [Limitations](submission/LIMITATIONS.md).

[LAGRANGE error-source investigation](submission/LAGRANGE_ERRORS.md) · Ten diagnostic blocks, separate from confirmation statistics.

## Start here

| Challenge component | Evidence and explanation |
|---|---|
| Part 1 — LAGRANGE (30%) | [Results](submission/PART_1_LAGRANGE.md) · [Notebook](notebooks/part1_lagrange.ipynb) · [CSV](submission/PART_1.csv) |
| Part 2 — IQM Resonance (70%) | [Results](submission/PART_2_RESONANCE.md) · [Notebook](notebooks/part2_resonance.ipynb) · [CSV](submission/PART_2.csv) |
| Theoretical correctness | [Witnesses and proof](submission/THEORETICAL_CORRECTNESS.md) |
| Hardware-specific implementation | [Optimization evidence](submission/HARDWARE_OPTIMIZATION.md) |
| Scalability and bonus directions | [Scaling analysis](submission/SCALABILITY.md) |
| Scientific limitations | [Assumptions and incomplete results](submission/LIMITATIONS.md) |
| Reproduction | [Offline workflow](submission/REPRODUCIBILITY.md) |

See the [submission checklist](submission/README.md), [experiment index](docs/EXPERIMENT_INDEX.md), and [documentation index](docs/DOCUMENTATION_INDEX.md).

## Status

Both notebooks reproduce the raw CSVs offline. [GHZ-5 tomography](notebooks/ghz5_tomography_confirmation.ipynb) uses ten fresh jobs and excludes its exploratory pilot. Review the [draft answers](submission/FORM_ANSWERS.md), confirm public access to the published files and verify the live form before submission.

Two 13 December Emerald Cluster-22 jobs were completed: one witness-only and one eight-circuit batch combining readout references with the witness. Both were inconclusive and are excluded from confirmed results. The batched design substantially reduced submission overhead; however, shorter queue observation does not establish a faster queue advantage because queue availability is dynamic.

## Team

Bereke · Bekzhan · Solano — [contributions and ownership](docs/TEAM_CONTRIBUTIONS.md).
