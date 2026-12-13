# Beyond Binary

**Scalable multipartite entanglement certification on IQM quantum computers**  
QuTO Hackathon 2026 · IQM Challenge — Witness My Entanglement!

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

## Overview

We prepare GHZ and linear cluster states, certify genuine multipartite entanglement using fidelity and stabilizer witnesses, and adapt circuits to the connectivity of LAGRANGE Spark, IQM Garnet and IQM Emerald. We distinguish measured hardware results from exploratory pilots, simulations and planned experiments.

**21 genuinely entangled qubits on Emerald** · **14-qubit GHZ on Garnet** · **Four orthogonal ideal GHZ-10 targets**. The [Part 2 notebook](notebooks/part2_resonance.ipynb) reproduces ten rows from 90 distinct jobs. The proposed 30% scalability and 10% flexibility weighting awaits team approval.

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
| Cluster-15 | Garnet | 10 | 0.526770 | 0.016721 | 0.518218 |
| Cluster-20 | Emerald | 10 | 0.546411 | 0.013971 | 0.537859 |
| Cluster-21 | Emerald | 10 | 0.521509 | 0.013684 | 0.512957 |

The [four-target GHZ-10 series](submission/PART_2_RESONANCE.md#flexibility) shares ten jobs across the four rows. All simultaneous lower bounds exceeded 0.5 (minimum 0.517888). Ideal statevectors are orthogonal. Noisy-state overlap was not measured. The [modular GHZ filter](docs/research/GHZ_CERTIFICATION.md) isolates coherence with n+1 settings. The [half-credit witness](docs/research/CLUSTER_PACKING.md) certifies Cluster-15 and Cluster-21 with two settings each.

All listed series use raw counts without post-selection or readout mitigation. Each pooled lower bound exceeds 0.5 under trusted-measurement, common-preparation and sampling assumptions. Pooled certification does not mean every individual run passed; Cluster-20 retained its individually inconclusive run. Pilot inclusion and incomplete hardware provenance are documented in [Limitations](submission/LIMITATIONS.md).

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

[Scale limits](submission/PART_2_RESONANCE.md#what-scales-and-where-it-stops) · The fixed-setting Cluster-16 and Cluster-22 tests were inconclusive. A [separate randomized Cluster-22 series](submission/final_review/README.md) passed outside the official CSV. The Cluster-14 confirmation archive is unavailable. These three cases stay outside the certified table.

## Team

Bereke · Bekzhan · Solano — [contributions and ownership](docs/TEAM_CONTRIBUTIONS.md).
