# Part 2 — IQM Resonance (70%)

> **13 December 2026** · Review copy including the fresh Cluster-21 series. The team has yet to confirm the final links and submit the Google Form.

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
| Cluster-21 | Emerald | Half-credit witness | 10 | 0.52150879 | 0.5 | 0.01368383 | 1.57184 | 0.512957 |

**Cluster-21** is the largest confirmed target. All ten [fresh jobs](../results/raw/cluster_confirmation/emerald21_v2_c4624b70) used calibration `c4624b70-b1e9-4087-b01e-8aee0dd59b8e`, 20 CZ and depth 5 per color. The [primary GME score](../docs/research/CLUSTER_PACKING.md) passed the pooled test. Only two individual lower limits exceeded 0.5. The secondary two-color score failed (mean 0.49252930, pooled lower limit 0.48397722). Neither historical series contributed counts. The one-sided Hoeffding limit assumes independent shots and trusted settings with common preparation. It does not account for history-dependent selection or calibration drift.

**Sources:** [GHZ-only Part 2 CSV](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ_PART2_SUBMISSION.csv) · [GHZ reproduction notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) · [Cluster-20 statistics](../results/raw/cluster_confirmation/emerald20_v1/summary.json) · [Cluster-20 raw archives](../results/raw/cluster_confirmation/emerald20_v1) · [Cluster confirmation and audit implementation](../src/cluster_confirm.py).

[Combined organizer CSV](PART_2.csv) · [Offline notebook](../notebooks/part2_resonance.ipynb) · [Form answers](FORM_ANSWERS.md). The five CSV links target the integrated branch and require verification after publication.

## Flexibility

GHZ and cluster are different families. Multiple GHZ sizes demonstrate scaling, not mutual orthogonality at a fixed Hilbert-space dimension. Phase- and bit-flipped GHZ basis targets are a potential further orthogonal-state experiment, but no such hardware confirmation is claimed here.

GHZ-15/20 and Cluster-22/24 pilots remain inconclusive. The two additional 13 December Cluster-22 Emerald jobs were also inconclusive: witness-only score `0.470459`, lower limit `0.443415`; batched references/witness score `0.421387`, lower limit `0.394343`. Keep these out of confirmed rows; see the [experiment index](../docs/EXPERIMENT_INDEX.md). Further experiments depend on resources.
