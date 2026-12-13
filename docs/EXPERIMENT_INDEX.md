# Experiment index

[Part 1 CSV](../submission/PART_1.csv) · [Part 1 notebook](../notebooks/part1_lagrange.ipynb) · [Part 2 CSV](../submission/PART_2.csv) · [Part 2 notebook](../notebooks/part2_resonance.ipynb)

Part 1 contains five rows from 50 jobs including two conditional Mermin tests. The original GHZ-5 and Cluster-5 series each include a pilot and nine follow-ups. Selection was not documented for the GHZ pilot. Part 2 contains ten rows from 90 jobs. Four ideal GHZ labels share ten jobs. The largest official fixed-setting result is Cluster-21.

## Supplemental confirmations outside the official tables

The [later review](../submission/final_review/README.md) includes eight [Cluster-12 labels](../results/raw/garnet_confirm_cluster12_20261213-101407) and two Emerald grids with simultaneous limits within each family. [Randomized Cluster-22](../results/raw/emerald_screen_confirm22_v1) passed separately with mean 0.620573 and pointwise lower limit 0.541572 across 960 draws in ten fresh jobs. Its 16-batch pilot is excluded. This does not change the fixed-setting result below.

## Confirmation series

| State / device | Repetitions / shots | Evidence |
|---|---|---|
| Cluster-15 Garnet | 10 / 81,920 | [Half-credit confirmation](../results/raw/garnet_confirm15_20261213-051104/scores.json) |
| Cluster-21 Emerald | 10 / 81,920 | [Fresh QB16 series](../results/raw/cluster_confirmation/emerald21_v2_c4624b70) · half-credit lower 0.512957 · prior series excluded |
| GHZ-10 basis Garnet | 10 / 81,920 total | [Four targets](../results/raw/ghz/orthogonal_garnet_07812df3/ghz10) · shared jobs · simultaneous limits · pilot excluded |
| GHZ-5 LAGRANGE | 10 / 20,480 | [result row](../results/processed/ghz/ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_part1.csv); [offline GHZ notebook](../notebooks/ghz_submission_reproduction.ipynb) |
| GHZ-5 tomography LAGRANGE | 10 / 1,244,160 | [Fresh jobs](../results/raw/ghz/ghz5_tomography_confirmation) · [Paired analysis](../notebooks/ghz5_tomography_confirmation.ipynb) · Pilot excluded |
| Cluster-5 LAGRANGE | 10 / 40,960 | [pilot](../results/raw/cluster5_lagrange_pilot_20261213-041730); [follow-ups](../results/raw/cluster5_lagrange_9reps_20261213-041920); [per-run statistics](../results/processed/lagrange/cluster5_runs.csv) |
| GHZ-10 Garnet | 10 / 20,480 | [summary](../results/processed/ghz/ghz10_garnet_tree_10runs_20261212T170123Z_ea3ab771_summary.json); [notebook](../notebooks/ghz_submission_reproduction.ipynb) |
| GHZ-13 Garnet | 10 / 81,920 | [summary](../results/processed/ghz/ghz13_garnet_modular_10runs_summary.json); [analysis](../notebooks/ghz13_modular_10run_analysis.ipynb) |
| GHZ-14 Garnet | 10 / 81,920 | [pilot](../results/raw/ghz14_garnet_modular_pilot_20261213-024606); [follow-ups](../results/raw/ghz14_garnet_modular_9reps_20261213-030301); [validation](../results/processed/ghz/ghz14_garnet_modular_validation.json) |
| Cluster-20 Emerald | 10 / 81,920 | [raw runs](../results/raw/cluster_confirmation/emerald20_v1); [summary](../results/raw/cluster_confirmation/emerald20_v1/summary.json) |

## Conditional Mermin rows and LAGRANGE diagnostics

| Study | Jobs / shots | Evidence |
|---|---|---|
| GHZ-5 Mermin | 10 / 81,920 | [Dedicated test](../submission/MERMIN.md) · [Notebook](../notebooks/ghz5_mermin.ipynb) · Six QB5 context flags limit interpretation |
| GHZ-5 Mermin timing | 10 / 327,680 across both arms | [Paired study](../submission/QB5_OPTIMIZATION.md) · Timing arm in CSV · context contrast fell 55.42% without a demonstrated score gain |
| QB5 product references | 10 / 266,240 | [Localization](../submission/QB5_LOCALIZATION.md) · primary contrasts inconclusive |
| GHZ-5 error controls | 10 / 194,560 | [Matched controls](../submission/LAGRANGE_ERRORS.md) · [Notebook](../notebooks/lagrange_error_study.ipynb) · Dominant cause unresolved |

## Excluded from the official table

**Cluster-14 Garnet.** The [team report](research/GARNET_CLUSTER.md#hardware-findings) lists a positive ten-job result, but `results/raw/garnet_confirm14_20261213-044811/` is absent from the integrated repository. Keep this result unverified pending raw records.

## Inconclusive confirmation series

[Cluster-22 Emerald](../results/raw/cluster_confirmation/emerald22_qb8_c4624b70/summary.json) · QB8 extension, ten fresh jobs, 81,920 shots. Half-credit mean 0.505334 and pooled lower 0.496782. The [matched QB15/QB8 screen](../results/raw/cluster_batches/cluster22_matched_c4624b70) was excluded.

[Cluster-16 Garnet](../results/raw/garnet_confirm16_20261213-051420/scores.json) | 13 Dec, ten jobs, 81,920 shots. Original lower 0.445598, half credit 0.481597. Exclude from certified rows.

## Exploratory / inconclusive hardware pilots

### Garnet cluster comparison · 13 December 2026


[Matched 15/16/17 screen](../results/raw/garnet_scale15_16_17_20261213-053253) · one job, 24,576 shots. The 15-site control passed, while both larger candidates were inconclusive. The 16-site candidate used a different path from the completed ten-job series.

The earlier 14/17/19 pilot below is transcribed from the [team report](research/GARNET_CLUSTER.md). The source folder is absent. Each cell gives score / pointwise one-sided 95% lower limit.

| Sites | Original | Packing | Half credit |
|---|---:|---:|---:|
| 14 | 0.52246 / 0.49542 | 0.54076 / 0.51372 | 0.54956 / 0.52252 |
| 17 | 0.35449 / 0.32745 | 0.38825 / 0.36120 | 0.40381 / 0.37676 |
| 19 (primary) | 0.26147 / 0.23443 | 0.30890 / 0.28185 | 0.33081 / 0.30377 |

These reported pilot values cannot be recounted here. The [half-credit proof](research/CLUSTER_PACKING.md) covers the fixed-setting protocol.

### Other pilots

| Experiment | Status / evidence |
|---|---|
| GHZ-5 tomography LAGRANGE | [Single 124,416-shot pilot](../results/processed/ghz/tomography_512/report.md) excluded from the ten fresh jobs |
| GHZ-15 Garnet | Not certified at individual 95% rule; [raw pilot](../results/raw/ghz15_garnet_modular_pilot_20261213-022850) |
| GHZ-20 Emerald | Not certified; [pilot summary](../results/raw/ghz/ghz20_emerald_modular_pilot_20261212T202812Z_104b3c03/summary.json) |
| Cluster-5/10/15 Emerald | Exploratory single repetitions; [pilot descriptions](research/README_CLUSTER.md) |
| Cluster-17/20 Emerald | Exploratory pilots; [archive](../results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) |
| Cluster-20/21 Emerald | [QB16 pilot](../results/raw/cluster_batches/emerald20_21_v1) · 16,384 shots excluded from confirmation · [witness and offline comparisons](research/CLUSTER_PACKING.md) |
| Cluster-22/24 Emerald | Inconclusive; [archive](../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) |
| Garnet 15/16/17 scale screen | Collected job `01a26dac-e5ed-70bb-8bcb-47bcef32887d`: 15 passed half-credit (lower `0.513850`), while 16/17 remained inconclusive |
| Emerald 21 partial series | Five local runs complete; run 06 submitted ID `01a26d65-9476-7178-9377-2e19bde4ce6e` has no local outcome. The [one-run replacement](../results/raw/cluster_confirmation/emerald21_v1_replacement_20261213) is separate. Neither historical series enters the fresh v2 result |
| Cluster-22 witness, 13 Dec Emerald | Inconclusive at score `0.470459`, lower limit `0.443415`; [raw archive](../results/raw/cluster/56de67f0abed4bce886b923366f5c3e4) |
| Cluster-22 batched references + witness, 13 Dec Emerald | Inconclusive at score `0.421387`, lower limit `0.394343`; [raw archive](../results/raw/cluster/182b04afb7c5406b8e17fd262341673b); [processed summary](../results/processed/cluster_diagnostics/cluster22_batched_20261213.md) |

## Other evidence

| Material | Category |
|---|---|
| [Hardware diagnostics](../notebooks/hardware_results.ipynb) | Z endpoint population, not a GME certificate |
| [Garnet preflight](../results/processed/preflight_garnet.csv) | Compiler comparison |
| [GHZ noise scaling](../results/simulated/ghz/ghz_noise_scaling_summary.csv) | Simulation |
| [Cluster scaling](research/CLUSTER_SCALING.md) | Offline model |
| [GHZ-5 tomography manifest](../results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) | Frozen acquisition protocol for 243 settings × 512 shots |

Keep raw, processed and simulated evidence distinct. These navigational tables do not replace the organizer's CSVs.
