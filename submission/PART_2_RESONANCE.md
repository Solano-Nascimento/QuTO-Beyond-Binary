# Part 2 — IQM Resonance (70%)

> **13 December 2026** · Review copy including the four-target Garnet series. The team has yet to confirm the final links and submit the Google Form.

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

[Combined organizer CSV](PART_2.csv) · [Offline notebook](../notebooks/part2_resonance.ipynb) · [Form answers](FORM_ANSWERS.md). The nine CSV links target the integrated branch and require verification after publication.

## Flexibility

### Four GHZ targets on the same ten Garnet qubits

[Native circuits and Gram matrix](../results/processed/ghz/orthogonal_garnet_07812df3/ghz10/plan.json) · [Raw pilot and ten fresh jobs](../results/raw/ghz/orthogonal_garnet_07812df3/ghz10) · [Analysis](../src/ghz_orthogonal_series.py)

| Target | Mean lower-bound score | Sample SD | Margin | Simultaneous lower 95% |
|---|---:|---:|---:|---:|
| GHZ+ | 0.539648 | 0.016670 | 2.37847 | 0.518962 |
| GHZ− | 0.538574 | 0.017507 | 2.20334 | 0.517888 |
| X₀ GHZ+ | 0.565137 | 0.011827 | 5.50736 | 0.544450 |
| X₀ GHZ− | 0.564648 | 0.021503 | 3.00647 | 0.543962 |

For $b\in\{0,1\}$ and $s\in\{+1,-1\}$ the ideal target is $X_0^b(|0^{10}\rangle+s|1^{10}\rangle)/\sqrt{2}$. Different b values have disjoint support and opposite signs cancel in the inner product. Statevector verification of the compiled preparations gave the identity Gram matrix. On hardware, all four preparations certified genuine ten-party entanglement. Mixed outputs can overlap. We did not measure their pairwise overlaps.

The Z projector accepts integers b and 1023−b, with logical qubit 0 in the least significant bit. The X projector accepts parity eigenvalue s. These commuting projectors intersect in the target ray, so their product dominates their sum minus identity. This gives the fidelity lower bound $P_Z+P_X-1$. Each target has largest squared Schmidt coefficient 1/2 across every cut. A lower limit above 1/2 excludes biseparable mixtures.

The fixed logical order was QB9, QB4, QB8, QB5, QB1, QB3, QB13, QB10, QB6, QB2 on calibration `07812df3-2b4e-485c-869d-c38f5e4afb33`. The tree followed rooted traversal order. The sign was set on the root and the optional bit flip applied to QB9. Both settings of each target had identical preparation hashes. Every circuit used nine native CZ gates without swaps, with depth 10 for Z and 11 for X.

The excluded matched pilot passed the frozen screen for all four scores (>0.520687). Ten new jobs each contained eight circuits in fixed order with 1,024 shots each. No mitigation or post-selection was applied. These four CSV rows share ten job IDs, distinct from the original GHZ-10 experiment. For each target the two setting proportions each use 10,240 shots. Direct one-sided Hoeffding on their sum gives penalty $\sqrt{\ln(80)/10240}=0.02068652$. Bonferroni controls the four pooled statements at 95% family confidence without requiring independence between targets. This assumes independent shots, trusted measurements and comparable preparation across settings. Fixed order leaves potential drift and context effects. The bounds apply to pooled data, not every job.

GHZ-15/20 and Cluster-22/24 pilots remain inconclusive. The two additional 13 December Cluster-22 Emerald jobs were also inconclusive: witness-only score `0.470459`, lower limit `0.443415`; batched references/witness score `0.421387`, lower limit `0.394343`. Keep these out of confirmed rows; see the [experiment index](../docs/EXPERIMENT_INDEX.md). Further experiments depend on resources.
