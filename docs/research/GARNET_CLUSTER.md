# Garnet linear cluster experiments · 13 December 2026

## Resume here

The offline [audit](../../src/garnet_cluster_audit.py) recounts the two confirmation series and the separate screen in [Part 2](../../notebooks/part2_resonance.ipynb). The ten fresh jobs per size each measured two colors at 4,096 shots per color. No post-selection or inversion enters these results.

| Series | Half-credit pooled lower 95% | Decision against 0.5 |
|---|---:|---|
| [Cluster-15](../../results/raw/garnet_confirm15_20261213-051104) | 0.518218 | Certified |
| [Cluster-16](../../results/raw/garnet_confirm16_20261213-051420) | 0.481597 | Inconclusive |

The Cluster-15 manifest records requested calibration `07812df3-2b4e-485c-869d-c38f5e4afb33`. Returned calibration is not independently established by that field. The [eight Cluster-12 labels](../../results/raw/garnet_confirm_cluster12_20261213-101407) belong to a separate [family analysis](../../submission/final_review/README.md).

## Decision rule

For each color award 1 for no failures, ½ when two failed generators have disjoint supports and 0 otherwise. Add the color means and subtract one. The [proof](CLUSTER_PACKING.md) bounds biseparable scores by ½. This score tests GME and does not estimate fidelity.

## Offline layout search for 15–18 Garnet sites

`src.hardware.garnet_layout_study` ranks connected simple paths using the 1,000-shot edge benchmark. It then checks mock transpilation for zero routing CZ and equal witness preparation prefixes. The search is a Bell-agreement proxy, not a hardware noise model.

Machine-readable offline results are saved in [garnet_layout_search.csv](../../results/simulated/cluster_diagnostics/garnet_layout_search.csv).

## Matched screen

One [six-circuit job](../../results/raw/garnet_scale15_16_17_20261213-053253/job_000_rep00.json) returned 24,576 shots. The [scores](../../results/raw/garnet_scale15_16_17_20261213-053253/scores.json) are descriptive. The 16-site path differs from the ten-job series.

| Candidate | Original score/lower | Half-credit score/lower |
|---|---:|---:|
| Confirmed 15 | 0.510254 / 0.483210 | 0.540894 / 0.513850 |
| Candidate 16 | 0.469238 / 0.442194 | 0.499390 / 0.472346 |
| Candidate 17 | 0.431641 / 0.404597 | 0.475830 / 0.448786 |

## Hardware findings

**Historical reports without complete local evidence.** The previous log reported Cluster-14 half-credit mean 0.562427 and lower 0.553875. The underlying ten jobs are unavailable here. Exclude these values from verified results. This gap concerns the cluster state only. The GHZ-14 archive is separate.

The following earlier references have no corresponding local file or directory. They cannot substantiate the reported schedule comparisons, random pilots or redundant readout studies.

- `cluster_garnet_20261213-042712`
- `garnet_compare_20261213-044708`
- `garnet_confirm14_20261213-044811`
- `garnet_random14_20261213-044837`
- `garnet_random14_20261213-045704`
- `garnet_random17_20261213-044900`
- `garnet_random17_20261213-045735`
- `garnet_scale15_16_17_20261213-052751`
- `garnet_scale15_16_20261213-050117`
- `garnet_vote6_20261213-050218`
