# Experiment index

**13 Dec 2026 | [Final data and decision rule](../submission/final_review/README.md)** Emerald Cluster-22 confirmed with 960 fresh random stabilizer draws across ten jobs. Mean 0.620573, pointwise lower 0.541572. Eight Garnet targets and both Emerald grids confirmed. All acquisitions complete. Older queue instructions below are historical.


[Cluster-12 family](../results/raw/garnet_confirm_cluster12_20261213-101407) | 655,360 shots excluding pilot | [Scale and identification](../results/processed/cluster_diagnostics/scale_and_family.png) | [GHZ controls](../results/processed/cluster_diagnostics/emerald_ghz.png)

**13 Dec 2026 | [Current cluster handoff](research/GARNET_CLUSTER.md#resume-here)** | Garnet Cluster-15 passed (half-credit lower 0.518218). Cluster-16 completed, inconclusive (0.481597). Both used ten fresh jobs. Do not rerun confirm16. Next review the proof and screen alternative 16-site paths offline.

> **13 December 2026** · Integrated evidence through `be12ede` (PR #15). See the [experiment review and next steps](team/EXPERIMENT_PLAN.md) for pilot decisions and proposed shot budgets.

## Confirmation series

| State / device | Repetitions / shots | Evidence |
|---|---|---|
| Cluster-15 Garnet | 10 / 81,920 | [Half-credit confirmation](../results/raw/garnet_confirm15_20261213-051104/scores.json) |
| Cluster-14 Garnet | 10 / 81,920 | [New confirmation](research/GARNET_CLUSTER.md#hardware-findings) · pilot excluded · both scores pass · outside current submission CSV |
| GHZ-5 LAGRANGE | 10 / 20,480 | [result row](../results/processed/ghz/ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_part1.csv); [offline GHZ notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) |
| GHZ-5 tomography LAGRANGE | 10 / 1,244,160 | [Fresh jobs](../results/raw/ghz/ghz5_tomography_confirmation) · [Paired analysis](../notebooks/ghz5_tomography_confirmation.ipynb) · Pilot excluded |
| Cluster-5 LAGRANGE | 10 / 40,960 | [pilot](../results/raw/cluster5_lagrange_pilot_20261213-041730); [follow-ups](../results/raw/cluster5_lagrange_9reps_20261213-041920); [per-run statistics](../results/processed/lagrange/cluster5_runs.csv) |
| GHZ-10 Garnet | 10 / 20,480 | [summary](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz10_garnet_tree_10runs_20261212T170123Z_ea3ab771_summary.json); [notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) |
| GHZ-13 Garnet | 10 / 81,920 | [summary](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz13_garnet_modular_10runs_summary.json); [analysis](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz13_modular_10run_analysis.ipynb) |
| GHZ-14 Garnet | 10 / 81,920 | [pilot](../results/raw/ghz14_garnet_modular_pilot_20261213-024606); [follow-ups](../results/raw/ghz14_garnet_modular_9reps_20261213-030301); [validation](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz14_garnet_modular_validation.json) |
| Cluster-20 Emerald | 10 / 81,920 | [raw runs](../results/raw/cluster_confirmation/emerald20_v1); [summary](../results/raw/cluster_confirmation/emerald20_v1/summary.json) |

## Separate LAGRANGE studies

| Study | Jobs / shots | Evidence |
|---|---|---|
| GHZ-5 Mermin | 10 / 81,920 | [Dedicated test](../submission/MERMIN.md) · [Notebook](../notebooks/ghz5_mermin.ipynb) · Six QB5 context flags limit interpretation |
| GHZ-5 error controls | 10 / 194,560 | [Matched controls](../submission/LAGRANGE_ERRORS.md) · [Notebook](../notebooks/lagrange_error_study.ipynb) · Dominant cause unresolved |

## Inconclusive confirmation series

[Cluster-16 Garnet](../results/raw/garnet_confirm16_20261213-051420/scores.json) | 13 Dec, ten jobs, 81,920 shots. Original lower 0.445598, half credit 0.481597. Exclude from certified rows.

## Exploratory / inconclusive hardware pilots

### Garnet cluster comparison · 13 December 2026


[Follow-up log and reproduction commands](research/GARNET_CLUSTER.md) · 15 additional jobs covering confirmation, layouts, CZ layers and sampled stabilizers. The following table covers only the initial pilot.

[One job](../results/raw/cluster_garnet_20261213-042712) · [Scores](../results/raw/cluster_garnet_20261213-042712/scores.json) · 24,576 shots. The three scores reuse the same two fixed bases per size. Each cell gives score / pointwise one-sided 95% lower limit.

| Sites | Original | Packing | Half credit |
|---|---:|---:|---:|
| 14 | 0.52246 / 0.49542 | 0.54076 / 0.51372 | 0.54956 / 0.52252 |
| 17 | 0.35449 / 0.32745 | 0.38825 / 0.36120 | 0.40381 / 0.37676 |
| 19 (primary) | 0.26147 / 0.23443 | 0.30890 / 0.28185 | 0.33081 / 0.30377 |

The primary target was inconclusive. The 14-site secondary result motivates independent replication. At 17 and 19 sites the three most frequently failed checks are centered on QB7, QB12 and QB11 (9.28–10.91%). Each check also measures neighbors. This cannot identify an individual faulty qubit. Compare alternative 17-site paths at fixed depth before adding gates.

The [half-credit proof](research/CLUSTER_PACKING.md) applies to these fixed settings. [Random stabilizer sampling](research/CLUSTER_SCALING.md) and [redundancy and scheduling comparisons](research/CLUSTER_TRADEOFF.md) remain simulation studies. Evaluate sampled stabilizers separately at equal shot budget. Compare both fixed-setting scores on every scheduling variant. Validate any redundant readout on known patterns before interpreting decoded data.

### Other pilots

| Experiment | Status / evidence |
|---|---|
| GHZ-5 tomography LAGRANGE | [Single 124,416-shot pilot](../results/processed/ghz/tomography_512/report.md) excluded from the ten fresh jobs |
| GHZ-15 Garnet | Not certified at individual 95% rule; [raw pilot](../results/raw/ghz15_garnet_modular_pilot_20261213-022850) |
| GHZ-20 Emerald | Not certified; [pilot summary](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/raw/ghz/ghz20_emerald_modular_pilot_20261212T202812Z_104b3c03/summary.json) |
| Cluster-5/10/15 Emerald | Exploratory single repetitions; [pilot descriptions](research/README_CLUSTER.md) |
| Cluster-17/20 Emerald | Exploratory pilots; [archive](../results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) |
| Cluster-20/21 Emerald | [QB16 pilot](../results/raw/cluster_batches/emerald20_21_v1) · 16,384 shots excluded from confirmation · [witness and offline comparisons](research/CLUSTER_PACKING.md) |
| Cluster-22/24 Emerald | Inconclusive; [archive](../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) |
| Garnet layout screen 15/16/17 | Offline only; six circuits, 24,576 shots planned, no submission |
| Garnet 15/16/17 live preflight | Live native compilation passed at calibration `07812df3-2b4e-485c-869d-c38f5e4afb33`; no routing CZ; no job submitted |
| Garnet 15/16/17 scale screen | Collected job `01a26dac-e5ed-70bb-8bcb-47bcef32887d`: 15 passed half-credit (lower `0.513850`), while 16/17 remained inconclusive |
| Emerald 21 partial series | Five local runs complete; run 06 submitted ID `01a26d65-9476-7178-9377-2e19bde4ce6e` awaiting verified raw counts |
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
