# Experiment index

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

## Confirmation series

| State / device | Repetitions / shots | Evidence |
|---|---|---|
| GHZ-5 LAGRANGE | 10 / 20,480 | [result row](../results/processed/ghz/ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_part1.csv); [offline GHZ notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) |
| Cluster-5 LAGRANGE | 10 / 40,960 | [pilot](../results/raw/cluster5_lagrange_pilot_20261213-041730); [follow-ups](../results/raw/cluster5_lagrange_9reps_20261213-041920); [per-run statistics](../results/processed/lagrange/cluster5_runs.csv) |
| GHZ-10 Garnet | 10 / 20,480 | [summary](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz10_garnet_tree_10runs_20261212T170123Z_ea3ab771_summary.json); [notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) |
| GHZ-13 Garnet | 10 / 81,920 | [summary](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz13_garnet_modular_10runs_summary.json); [analysis](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz13_modular_10run_analysis.ipynb) |
| GHZ-14 Garnet | 10 / 81,920 | [pilot](../results/raw/ghz14_garnet_modular_pilot_20261213-024606); [follow-ups](../results/raw/ghz14_garnet_modular_9reps_20261213-030301); [validation](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz14_garnet_modular_validation.json) |
| Cluster-20 Emerald | 10 / 81,920 | [raw runs](../results/raw/cluster_confirmation/emerald20_v1); [summary](../results/raw/cluster_confirmation/emerald20_v1/summary.json) |

## Exploratory / inconclusive hardware pilots

| Experiment | Status / evidence |
|---|---|
| GHZ-15 Garnet | Not certified at individual 95% rule; [raw pilot](../results/raw/ghz15_garnet_modular_pilot_20261213-022850) |
| GHZ-20 Emerald | Not certified; [pilot summary](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/raw/ghz/ghz20_emerald_modular_pilot_20261212T202812Z_104b3c03/summary.json) |
| Cluster-5/10/15 Emerald | Exploratory single repetitions; [pilot descriptions](research/README_CLUSTER.md) |
| Cluster-17/20 Emerald | Exploratory pilots; [archive](../results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) |
| Cluster-22/24 Emerald | Inconclusive; [archive](../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) |
| Cluster-22 witness, 13 Dec Emerald | Inconclusive at score `0.470459`, lower limit `0.443415`; [raw archive](../results/raw/cluster/56de67f0abed4bce886b923366f5c3e4) |
| Cluster-22 batched references + witness, 13 Dec Emerald | Inconclusive at score `0.421387`, lower limit `0.394343`; [raw archive](../results/raw/cluster/182b04afb7c5406b8e17fd262341673b); [processed summary](../results/processed/cluster_diagnostics/cluster22_batched_20261213.md) |

## Other evidence

| Material | Category |
|---|---|
| [Hardware diagnostics](../notebooks/hardware_results.ipynb) | Z endpoint population, not a GME certificate |
| [Garnet preflight](../results/processed/preflight_garnet.csv) | Compiler comparison |
| [GHZ noise scaling](../results/simulated/ghz/ghz_noise_scaling_summary.csv) | Simulation |
| [Cluster scaling](research/CLUSTER_SCALING.md) | Offline model |
| [GHZ-5 tomography manifest](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) | Planned hardware, not acquired |

Keep raw, processed and simulated evidence distinct. These navigational tables do not replace the organizer's CSVs.
