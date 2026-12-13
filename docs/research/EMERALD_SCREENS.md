# IQM evidence and manual experiments | 13 December 2026

## Resume here

**13 Dec 2026 | [Final data and decision rule](../../submission/final_review/README.md)** Emerald Cluster-22 confirmed with 960 fresh random stabilizer draws across ten jobs. Mean 0.620573, pointwise lower 0.541572. Eight Garnet targets and both Emerald grids confirmed. All acquisitions complete. Older queue instructions below are historical.

Start with [the verified 21/22 series](EMERALD_21_22_AUDIT.md) and [the new family](CLUSTER_FLEXIBILITY.md). The working tree is on feature/cluster-states. [PR 24](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/24) has newer shared submission files. Preserve both the working tree and the integrated evidence. Incorporate reviewed new rows into the integrated notebook and CSV together. Do not copy stale local tables over them.

The operator runs all live commands manually. The [event schedule](https://qubito.polito.it/hackathon/) lists a tentative noon coding stop, not a verified form cutoff. Check the organizer announcement before starting new series. Leave incomplete work exploratory. Never send tokens in chat.

## Hardware results

* [Garnet Cluster-12](../../results/raw/garnet_confirm_cluster12_20261213-101407) — 10 fresh jobs excluding [pilot](../../results/raw/garnet_cluster12_family_20261213-100109), 655,360 shots. Eight orthogonal ideal targets, all simultaneous lower limits above 0.633. Strongest addition for flexibility. [Eight-row table](../../results/processed/cluster_diagnostics/garnet_family.csv).
* [Emerald scale pilot](../../results/raw/emerald_screen_scale_v1) — one job, 73,728 shots. All seven prefixes and both grids share calibration c4624b70. Half credit at 21 sites scored 0.52966 with individual lower 0.50262 and simultaneous lower 0.49406 across nine tests. The earlier independent confirmation remains the evidence for 21. At 22 sites the individual lower was 0.49078. The observed mean first fell below 0.5 at 23. The 3x3 and 2x5 grids used 12 and 13 CZ and passed with simultaneous lower limits of 0.61967 and 0.66239. Grids use the ordinary graph witness. [Scale table](../../results/processed/cluster_diagnostics/emerald_scale.csv) · [Per-check rates](../../results/processed/cluster_diagnostics/emerald_scale_sites.csv).
* [Emerald GHZ and readout pilot](../../results/raw/emerald_screen_ghz_v1) — one job, 81,920 shots, same calibration. At 12 sites the simultaneous lower was 0.54534. At 14 it was 0.43035. This is a fixed rooted tree with the two-setting witness. The earlier Garnet modular result used a different protocol. [Raw and exploratory estimates](../../results/processed/cluster_diagnostics/emerald_ghz.csv).

![Scale pilot and decoded cluster labels](../../results/processed/cluster_diagnostics/scale_and_family.png)

![Emerald GHZ and held-out control patterns](../../results/processed/cluster_diagnostics/emerald_ghz.png)

## What limits scaling

On the 22-site path the most frequently failed stabilizers centered on QB43, QB49 and QB45 (6.03%, 5.10%, 4.54%). Each includes neighboring Z measurements. This identifies supports to investigate, without attributing the cause to a particular qubit.

The tree and grid ranking uses historical assignment, PRX and CZ proxies. The device checks current connectivity, calibration, preparation hashes, measurement wiring and CZ count before submission. The GHZ curve uses one growth order for all sizes. Fit log(raw score / predicted readout-only score) against n minus 1 using 6, 8, 10 and 12. The readout prediction uses independent asymmetric channels, both Z endpoints and X parity. Held-out predictions for 14, 15, 16 were 0.55576, 0.53339 and 0.51870 vs measured 0.46509, 0.46509 and 0.43481. The residual is not a gate-error estimate. A change in placement, decoherence, SPAM and crosstalk are confounded.

Calibration patterns and witness measurements shared a job. Fit per-site 0→1 and 1→0 rates to all-zero and all-one controls. Propagate the tensor-product inverse into the endpoint and X parity observables without clipping. Hold out four mixed patterns. QB26 gave 378/4096 incorrect zeros on all ones versus 41/4096 on repeated 1010 and 70/4096 on repeated 0011. The 8.23 percentage point discrepancy undermines transfer of this inverse. The processed GHZ-15 estimate of 0.71292 is exploratory only. No processed certificate, uncertainty propagation or official row is justified. Reference circuits use all 16 sites, another possible source of bias at smaller sizes.

## Manual commands

Run from the root with the project environment active. Use --offline for simulation, --live for live compilation without submission, --submit only to authorize a paid run, and --collect for ID-only recovery. All modes use the same [runner](../../src/hardware/emerald_screen.py) and [analysis](../../src/emerald_screen.py). A submitted mode uses a single results/raw/emerald_screen_MODE_v1 folder. Repeating --submit when that folder exists switches to collection. If an ID is absent, verify provider history before proceeding. A failed submission or a changed calibration stops the sequence. Do not delete the archive or append unplanned jobs.

| Mode | Jobs / total shots | Role |
|---|---:|---|
| scale | 1 / 73,728 | Completed. Do not repeat. |
| ghz | 1 / 81,920 | Completed. Do not repeat. |
| grids | 10 / 163,840 | Fresh 3x3 and 2x5 paired confirmation. Frozen pilot instructions, pilot excluded. Compare both means minus sqrt(ln(40)/40960) to 0.5. |
| random22 | 16 / 8,192 | Independent 1,024 masks × 8 shots, fixed QB8 path. Keep duplicates and signs. Require score above 0.57649 in the pilot. Verify live minimum shots and batch acceptance. |
| neighbors | 1 / 16,384 | QB26 prepared in 1. Randomize all eight assignments of QB18, QB25 and QB34 in each of two blocks, all remaining spectators in 0. Report three marginal contrasts with simultaneous two-sided Hoeffding intervals. |
| dd | 4 / 65,536 | GHZ-14 and GHZ-15 in every job, DD requested off/on/on/off. Estimate mean on minus mean off, exploratory. |

```powershell
python -m src.hardware.emerald_screen grids --collect
python -m src.hardware.emerald_screen random22 --collect
python -m src.hardware.emerald_screen neighbors --collect
python -m src.hardware.emerald_screen dd --collect
```

[IQM compilation options](https://docs.iqm.tech/iqm-client/api/iqm.iqm_client.models.CircuitCompilationOptions.html) expose DD by job. Check live support. A request does not verify how many pulses were inserted. The synthetic simulator checks ideal circuits and generic noise, not the physical effect of DD. Separate jobs may drift. Keep each DD condition in the same calibration.

## Simulation and optional work

`python -m src.challenge_evidence` reproduces the charts and CSVs. `python -m src.scale_frontier` regenerates [the simulation data](../../results/simulated/cluster_diagnostics/stim_frontier.csv) using the local 12 December export. Each point uses three repetitions of 2,048 shots per basis. The historical proxy has median two-qubit Pauli fault probability 0.003487 (5/4 times CZ infidelity) and symmetric readout flip rate 0.0145. These are sensitivity scenarios with independent faults and no timing, not hardware extrapolations. For both original two-setting witnesses, dividing both rates by ten passed at 100 sites and failed at 1,000. Dividing by 100 passed at 1,000. The modeled GHZ uses a chain, not the physical tree. Stim simulates Clifford circuits efficiently. Experimental certification at fixed noise is a separate question.

![Stim scenarios](../../results/simulated/cluster_diagnostics/stim_frontier.png)

`python -m src.stretch_studies` reproduces [offline tests](../../results/simulated/cluster_diagnostics/stretch.json). A parity-ancilla GHZ-6 test used 5 auxiliaries and two CX layers, with 15 classical corrections. Total depth is not constant. [IQM feedback primitives](https://docs.iqm.tech/iqm-client/api/iqm.iqm_client.models.html) do not guarantee compatible device feedback routes. A generic Dicke(5,2) preparation reached ideal overlap one, squared Schmidt bound 0.6 and 31 CX at depth 58 on a star proxy. Deprioritize both until hardware feasibility is established.

Completed Garnet Mermin series used three jobs and 57,344 shots for 6–8 sites. The [runner](../../src/hardware/mermin_garnet.py) includes every even-Y string in shuffled order. Verify with --offline first. Normalize by 2^(n−1), compare to 1/sqrt(2) with a union bound over the three sizes. Interpret conditionally on local measurements. A shared processor does not close locality or contextual-readout loopholes. No device-independent claim.
