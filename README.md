# Beyond Binary

**Scalable multipartite entanglement certification on IQM quantum computers**  
QuTO Hackathon 2026 · IQM Challenge — Witness My Entanglement!

> **Submission preparation snapshot — 13 December 2026.** Review draft, not a submitted Google Form. Integration baseline: `dc49915`. GHZ evidence awaiting [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) is linked to immutable commit `ccc6d5c`. Original files remain unchanged.

## Overview

We prepare GHZ and linear cluster states, certify genuine multipartite entanglement using fidelity witnesses, and adapt circuits to the connectivity of LAGRANGE Spark, IQM Garnet and IQM Emerald. We distinguish measured hardware results from exploratory pilots, simulations and planned experiments.

**20 genuinely entangled qubits** (largest reported confirmation series, Cluster-20) · **14-qubit GHZ** · **60 repetitions / 327,680 shots** across six reported confirmation series.

## Main experimental results

| State | Backend | Runs | Mean score | Sample SD | Pooled one-sided 95% lower bound |
|---|---|---:|---:|---:|---:|
| GHZ-5 | LAGRANGE | 10 | 0.728613 | 0.012035 | 0.701771 |
| Cluster-5 | LAGRANGE | 10 | 0.583594 | 0.017078 | 0.571499 |
| GHZ-10 | Garnet | 10 | 0.597656 | 0.015094 | 0.570814 |
| GHZ-13 | Garnet | 10 | 0.601331 | 0.010014 | 0.594917 |
| GHZ-14 | Garnet | 10 | 0.568762 | 0.011780 | 0.562348 |
| Cluster-20 | Emerald | 10 | 0.546411 | 0.013971 | 0.537859 |

All six series use raw counts without post-selection or readout mitigation. Each pooled lower bound exceeds 0.5 under trusted-measurement, common-preparation and sampling assumptions. Pooled certification does not mean every individual run passed; Cluster-20 retained its individually inconclusive run. Pilot inclusion and incomplete hardware provenance are documented in [Limitations](submission/LIMITATIONS.md).

## Start here

| Challenge component | Evidence and explanation |
|---|---|
| Part 1 — LAGRANGE (30%) | [Results](submission/PART_1_LAGRANGE.md) · [Two-state CSV draft](results/processed/lagrange/part1_draft.csv) |
| Part 2 — IQM Resonance (70%) | [Results](submission/PART_2_RESONANCE.md) · [GHZ-only CSV (pending integration)](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ_PART2_SUBMISSION.csv) |
| Theoretical correctness | [Witnesses and proof](submission/THEORETICAL_CORRECTNESS.md) |
| Hardware-specific implementation | [Optimization evidence](submission/HARDWARE_OPTIMIZATION.md) |
| Scalability and bonus directions | [Scaling analysis](submission/SCALABILITY.md) |
| Scientific limitations | [Assumptions and incomplete results](submission/LIMITATIONS.md) |
| Reproduction | [Offline workflow](submission/REPRODUCIBILITY.md) |

See the [submission checklist](submission/README.md), [experiment index](docs/EXPERIMENT_INDEX.md), and [documentation index](docs/DOCUMENTATION_INDEX.md).

## Status

Two distinct five-qubit state families have recorded ten-repetition raw series. GHZ-5 tomography is prepared but has no hardware result in this snapshot. The final cross-family Part 2 CSV, merged reproduction workflow and Google Form remain pending. Original source code, notebooks, results, tests and team logs stay at their original paths.

## Team

Bereke · Bekzhan · Solano — [contributions and ownership](docs/TEAM_CONTRIBUTIONS.md).
