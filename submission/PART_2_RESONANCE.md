# Part 2 — IQM Resonance (70%)

> **13 December 2026** · Integrated baseline `866a4ba` includes PRs #5, #8 and #9. Pending review and form submission.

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

**Sources:** [GHZ-only Part 2 CSV](../results/processed/ghz/GHZ_PART2_SUBMISSION.csv) · [GHZ reproduction notebook](../notebooks/ghz_submission_reproduction.ipynb) · [Cluster-20 statistics](../results/raw/cluster_confirmation/emerald20_v1/summary.json) · [Cluster-20 raw archives](../results/raw/cluster_confirmation/emerald20_v1) · [Cluster confirmation and audit implementation](../src/cluster_confirm.py).

[Combined organizer CSV](part2.csv) · [Offline reproduction](part2.ipynb)

## Flexibility

GHZ and cluster are different families. Multiple GHZ sizes demonstrate scaling, not mutual orthogonality at a fixed Hilbert-space dimension. Phase- and bit-flipped GHZ basis targets are a potential further orthogonal-state experiment, but no such hardware confirmation is claimed here.

GHZ-15/20 and Cluster-22/24 pilots remain inconclusive. Keep these out of confirmed rows; see the [experiment index](../docs/EXPERIMENT_INDEX.md). Further experiments depend on resources.
