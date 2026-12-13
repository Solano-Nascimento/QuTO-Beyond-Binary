# Part 2 — IQM Resonance (70%)

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

## Judging criteria

| Criterion | Weight within Part 2 |
|---|---:|
| Theoretical correctness | 25% |
| Sophistication of implementation / hardware-specific adjustments | 35% |
| Genuine multipartite entanglement qubit count | Suggested 30% |
| Flexibility across different (orthogonal) states | Suggested 10% |

The proposed 30% scalability and 10% flexibility split awaits team approval. Each must receive at least 10%, with a combined 40%. The suggestion is not an organizer decision or a submitted selection.

## Raw confirmation series

| State | Backend | Method | Runs | Mean | Threshold | Sample SD | Margin | Pooled lower 95% |
|---|---|---|---:|---:|---:|---:|---:|---:|
| GHZ-10 | Garnet | Two-setting tree witness | 10 | 0.59765625 | 0.5 | 0.01509378 | 6.46997 | 0.570814 |
| GHZ-13 | Garnet | Full modular tree witness | 10 | 0.60133099 | 0.5 | 0.01001367 | 10.11926 | 0.594917 |
| GHZ-14 | Garnet | Full modular tree witness | 10 | 0.56876205 | 0.5 | 0.01178041 | 5.83698 | 0.562348 |
| Cluster-15 | Garnet | Half-credit witness | 10 | 0.52677002 | 0.5 | 0.01672141 | 1.60094 | 0.518218 |
| Cluster-20 | Emerald | Two-color witness | 10 | 0.54641113 | 0.5 | 0.01397109 | 3.32194 | 0.537859 |
| Cluster-21 | Emerald | Half-credit witness | 10 | 0.52150879 | 0.5 | 0.01368383 | 1.57184 | 0.512957 |

The [supplemental randomized Cluster-22 series](final_review/README.md) passed with mean 0.620573 and pointwise lower limit 0.541572 across 960 fresh draws. It is separate from the fixed-setting test below and outside the official CSV.

**Cluster-21** is the largest target in the official CSV. All ten [fresh jobs](../results/raw/cluster_confirmation/emerald21_v2_c4624b70) used calibration `c4624b70-b1e9-4087-b01e-8aee0dd59b8e`, 20 CZ and depth 5 per color. The [primary GME score](../docs/research/CLUSTER_PACKING.md) passed the pooled test. Only two individual lower limits exceeded 0.5. The secondary two-color score failed (mean 0.49252930, pooled lower limit 0.48397722). Neither historical series contributed counts. The one-sided Hoeffding limit assumes independent shots and trusted settings with common preparation. It does not account for history-dependent selection or calibration drift.

## What scales and where it stops

The ten [organizer rows](PART_2.csv) represent 90 unique jobs. Four simultaneous GHZ targets share ten eight-circuit batches. Each GHZ-13 and GHZ-14 repetition requires two jobs. The historical GHZ-10 row and new GHZ+ row use separate acquisitions of the same ideal target. Each row uses the sample SD across ten repetitions. Margin is (mean − 0.5) / SD. The one-sided confidence limit measures shot noise separately.

**Modular GHZ.** The [full filter](../docs/research/GHZ_CERTIFICATION.md) uses one Z measurement and n equatorial settings. At k = n the alternating parity average cancels unwanted complementary coherences. Half the sum of endpoint population and filtered coherence gives the fidelity in expectation. Connected trees on Garnet limit two-qubit cost to n−1 CZ gates. GHZ-13 and GHZ-14 include their pilots. For GHZ-14 the calibration is recorded in manifests, with no independent returned calibration field.

**Cluster witnesses.** Two alternating X/Z colors suffice at every size. The conventional score adds the two probabilities of passing every check and subtracts one. The [half-credit rule](../docs/research/CLUSTER_PACKING.md) also awards ½ for an outcome with two failed generators on disjoint supports. Its biseparable ceiling is ½. It certifies GME under trusted measurements and does not estimate fidelity. Two CZ layers bound entangling depth along a connected path, while additional edges and readouts can still degrade the score.

**Garnet.** The [Cluster-15 archive](../results/raw/garnet_confirm15_20261213-051104) contains ten distinct jobs with 4,096 shots per color. Both settings share the preparation hash, 14 CZ gates, depth five and zero routing CZs. Four individual half-credit bounds passed. The conventional pooled lower limit was 0.488372 on the same counts. The [offline audit](../src/garnet_cluster_audit.py) checks logical wiring, settings, counts and job IDs. Calibration 07812df3 is the requested ID prefix. Returned names and calibration IDs were not independently logged. The earlier screening manifest is absent, so historical pilot exclusion relies on the operator log. The separate [matched screen](../results/raw/garnet_scale15_16_17_20261213-053253) reproduced the 15-site circuit hashes and yielded half-credit lower limits 0.513850, 0.472345 and 0.448786 for 15, 16 and 17 sites respectively. None of its shots entered confirmation.

| Excluded evidence | Half-credit mean | Sample SD | Pooled lower 95% | Decision |
|---|---:|---:|---:|---|
| [Cluster-16 Garnet](../results/raw/garnet_confirm16_20261213-051420) | 0.490149 | 0.014089 | 0.481597 | 10 jobs inconclusive |
| [Cluster-22 Emerald](../results/raw/cluster_confirmation/emerald22_qb8_c4624b70) | 0.505334 | 0.009100 | 0.496782 | 10 jobs inconclusive |

The [matched Emerald pilot](../results/raw/cluster_batches/cluster22_matched_c4624b70) selected QB8 over QB15 at the end of the confirmed path. The ten new QB8 jobs used 21 CZ gates in two layers with no swaps. The sample mean exceeded 0.5, but the frozen pooled test failed. Neither result proves absence of entanglement or a universal size limit. The [Cluster-14 report](../docs/research/GARNET_CLUSTER.md#hardware-findings) lacks its ten raw Garnet jobs in this checkout, so Cluster-14 is excluded. This does not affect the separate GHZ-14 archive.

[Combined organizer CSV](PART_2.csv) · [Offline notebook](../notebooks/part2_resonance.ipynb) · [Form answers](FORM_ANSWERS.md). All ten CSV entries link to the public `feature/ghz` notebook.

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
