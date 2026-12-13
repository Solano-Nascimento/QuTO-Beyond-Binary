# Part 2 — IQM Resonance (70%)

> **Submission preparation snapshot — 13 December 2026.** Review draft, not a submitted Google Form. Integration baseline: `dc49915`. GHZ evidence awaiting [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) is linked to immutable commit `ccc6d5c`. Original files remain unchanged.

## Judging criteria

| Criterion | Weight within Part 2 |
|---|---:|
| Theoretical correctness | 25% |
| Sophistication of implementation / hardware-specific adjustments | 35% |
| Genuine multipartite entanglement qubit count | Suggested 30% |
| Flexibility across different (orthogonal) states | Suggested 10% |

The last two weights are a team choice: each must receive at least 10%, with a combined 40%. The suggestion is not an organizer decision or a submitted selection.

## Raw confirmation series

| State | Backend | Method | Runs | Mean | Threshold | Sample SD | Margin | Pooled lower 95% |
|---|---|---|---:|---:|---:|---:|---:|---:|
| GHZ-10 | Garnet | Two-setting tree witness | 10 | 0.59765625 | 0.5 | 0.01509378 | 6.46997 | 0.570814 |
| GHZ-13 | Garnet | Full modular tree witness | 10 | 0.60133099 | 0.5 | 0.01001367 | 10.11926 | 0.594917 |
| GHZ-14 | Garnet | Full modular tree witness | 10 | 0.56876205 | 0.5 | 0.01178041 | 5.83698 | 0.562348 |
| Cluster-20 | Emerald | Two-color witness | 10 | 0.54641113 | 0.5 | 0.01397109 | 3.32194 | 0.537859 |

Largest reported confirmed size: **Cluster-20**, 81,920 shots and nine of ten individual lower limits above 0.5. All ten repetitions were retained.

**Sources:** [GHZ-only Part 2 CSV](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ_PART2_SUBMISSION.csv) · [GHZ reproduction notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) · [Cluster-20 statistics](../results/raw/cluster_confirmation/emerald20_v1/summary.json) · [Cluster-20 raw archives](../results/raw/cluster_confirmation/emerald20_v1) · [Cluster confirmation and audit implementation](../src/cluster_confirm.py).

This is a navigation draft, not the final organizer CSV. The combined CSV and final cluster notebook link remain pending; keep the exact organizer fields, including Raw / processed and Link to notebook.

## Flexibility

GHZ and cluster are different families. Multiple GHZ sizes demonstrate scaling, not mutual orthogonality at a fixed Hilbert-space dimension. Phase- and bit-flipped GHZ basis targets are a potential further orthogonal-state experiment, but no such hardware confirmation is claimed here.

GHZ-15/20 and Cluster-22/24 pilots remain inconclusive. Keep these out of confirmed rows; see the [experiment index](../docs/EXPERIMENT_INDEX.md). Further experiments depend on resources.
