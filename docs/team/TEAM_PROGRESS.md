# QuTO Beyond Binary | Team progress

**13 Dec 2026 | Submission review.** Executed the [LAGRANGE](../../notebooks/part1_lagrange.ipynb) and [Resonance](../../notebooks/part2_resonance.ipynb) notebooks independently of the checkout and again with local archive validation. Reproduced five rows from 50 jobs and 21 rows from 120 jobs respectively. Matched all 960 signed stabilizer counts for Cluster-22. No additional hardware calls. Two hashed JSON manifests require LF line endings on every OS.

**13 Dec 2026 | [Final data and decision rule](../../submission/final_review/README.md)** Emerald Cluster-22 confirmed with 960 fresh random stabilizer draws across ten jobs. Mean 0.620573, pointwise lower 0.541572. Eight Garnet targets and both Emerald grids confirmed. All acquisitions complete. Older queue instructions below are historical.




**Tomography confirmation** · Ten fresh LAGRANGE jobs, 501.097 execution seconds. [Analysis](../../notebooks/ghz5_tomography_confirmation.ipynb). The original pilot remains separate.

**13 December 2026** · Integration branch **feature/ghz** · [Challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Technical handoff](TEAM_HANDOFF.md) · [Cluster evidence](../research/README_CLUSTER.md)

Update this page in each PR. Check a box only when the named deliverable exists. Add a link, backend, run count and date for new evidence. Distinguish pilots, simulations, processed estimates and raw confirmation series. Replace the next action when it changes.

**LAGRANGE controls** · [Ten randomized blocks](../../submission/LAGRANGE_ERRORS.md) completed on 13 December. No further jobs authorized. Dominant cause unresolved.

**13 December · [Mermin study](../../submission/MERMIN.md)** · Ten dedicated LAGRANGE jobs in addition to the seven fidelity series. The score clears 8√2, but the context screen flags QB5. Preserve this qualification for judging.

## Submission readiness

**13 December · Solano · [Garnet cluster handoff](../research/GARNET_CLUSTER.md)**

- [x] Archive the three-size pilot and verify four offline studies. Register 15 new Garnet job IDs across four manifests, 147,456 requested shots. Operator reports IQM completion.
- [x] [Confirm Garnet Cluster-14](../research/GARNET_CLUSTER.md#hardware-findings) on ten fresh jobs, half-credit lower limit 0.553875 and original 0.528045. Audit the separate layout and scheduling job. Keep two CZ layers. The alternate 17-site path improved but remained inconclusive.
- [x] Simulate redundant readout and test QB6 on known inputs. Direct readout won this screen.
- [x] Audit confirm15 on ten fresh jobs. Retain Cluster-20 Emerald as largest confirmed baseline.
- [x] Independently review the half-credit implementation and cut argument locally. `test_cluster_packing.py` and layout tests pass.
- [x] Add an offline bipartite graph-state witness and arbitrary graph-state random-stabilizer implementation. Star and path ideal tests pass; half-credit remains explicitly limited to linear-path packing.
- [x] Screen alternative Garnet 15/16/17 paths offline. One 6-circuit, 24,576-shot layout probe is prepared; no hardware submission occurred.
- [x] Run the live Garnet preflight for the 15/16/17 screen. Calibration `07812df3-2b4e-485c-869d-c38f5e4afb33` matched, all six circuits had no routing CZ and each size pair had a common preparation hash.
- [x] Collect Garnet 15/16/17 job `01a26dac-e5ed-70bb-8bcb-47bcef32887d`. Results: confirmed15 original `0.510254`/`0.483210`, half-credit `0.540894`/`0.513850`; candidate16 half-credit `0.499390`/`0.472346`; candidate17 half-credit `0.475830`/`0.448786`.
- [x] Fix future Garnet job handling so `--submit` waits and collects counts in the same process, saving job JSON and `scores.json` before return.
- [ ] Audit the pending Emerald 21 run 06 by ID after authentication; do not resubmit or pool until calibration and raw counts are verified.

| Deliverable | Evidence today | Next decision |
|---|---|---|
| Part 1 · LAGRANGE (30%) | GHZ-5 and Cluster-5, ten jobs each including one pilot per state | Review [two-state draft](../../results/processed/lagrange/part1_draft.csv), pilot inclusion and code links. Review the ten-job tomography entry |
| Part 2 · Resonance (70%) | Garnet GHZ-14 reported and Emerald Cluster-20 confirmed, ten repetitions each | Reconcile GHZ evidence and retain both baselines while testing improvements offline |
| Shared execution | Hardware runner and mock records available | Bekzhan coordinates new jobs. Agree on budget, protocol, job IDs and stop conditions before submitting |
| Submission | [Both CSVs and notebooks](../../submission/README.md) reproduced offline | Verify judge access after publishing and approve [form answers](../../submission/FORM_ANSWERS.md) and weights |

## Confirmed hardware series

Team results reported by Bereke in d6075e3 and reconciled with the Cluster archives. All seven series use raw counts without postselection or readout mitigation. The largest certified sizes so far are Cluster-20 and GHZ-14.

| State | Backend | Runs | Mean score | Pooled 95% lower bound |
|---|---|---:|---:|---:|
| GHZ-5 | LAGRANGE | 10 | 0.72861 | 0.70177 |
| GHZ-5 tomography | LAGRANGE | 10 | 0.794298 | 0.784736 |
| Cluster-5 | LAGRANGE | 10 | 0.58359 | 0.57150 |
| GHZ-10 | Garnet | 10 | 0.59766 | 0.57081 |
| GHZ-13 | Garnet | 10 | 0.60133 | 0.59492 |
| GHZ-14 | Garnet | 10 | 0.56876 | 0.56235 |
| Cluster-20 | Emerald | 10 | 0.54641 | 0.53786 |

The team reports 70 repetitions and 1,571,840 shots across these series. Bereke independently reproduced the Cluster-5 scores and confirmed that all ten individual lower limits exceed 0.5.

## Bereke · GHZ and proof

- [x] Implement two-setting GHZ certification and compare star, tree and chain layouts. [GHZ notes](../research/README_GHZ.md)
- [x] Complete [LAGRANGE GHZ-5](../audits/STAGE_0.md), mean 0.72861 across ten jobs. The pilot has no native hash. Document any selection effect.
- [x] Report Garnet GHZ-10 mean 0.5977 over ten runs and GHZ-13 modular mean 0.6013, SD 0.0100 and margin 10.12 over ten runs. [Team report](TEAM_HANDOFF.md) · [GHZ-13 archive on Bereke's branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/1b9506b/results/processed/ghz/ghz13_garnet_modular_10runs_summary.json)
- [x] Record Emerald GHZ-20 pilot, score 0.37692 and lower limit 0.35663. Inconclusive. [Pilot and Garnet GHZ-15 preflight](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/1b9506b/results/processed/ghz/ghz20_emerald_and_ghz15_garnet_handoff.md)
- [x] Record Bekzhan's Garnet GHZ-14 series and [Bereke's audit](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/440ac59/Bereke%27s%20Update.md). One pilot plus nine repetitions, 20 job IDs and 81,920 shots. Reported mean 0.56876, sample SD 0.01178, margin 5.84 and pooled lower limit 0.56235. The GHZ-15 pilot remains inconclusive (0.50985, lower limit 0.48957).
- [x] Reconcile GHZ results from merged PR #5. Preserve the GHZ-14 calibration and circuit provenance limitations.
- [x] Integrate the GHZ proofs and notebooks and cross-check all four GHZ rows against the combined CSVs.
- [x] Prepare the [revised GHZ-5 tomography plan](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5c/Bereke%27s%20Update.md) on Bereke's branch. The 13 December revision keeps all 243 settings and halves the allocation to 512 shots each (124,416 total). Bereke reports no submission at that revision. The operator later confirmed available resources and authorized ten fresh jobs.

## Solano · Cluster states and readout research

- [x] Audit the ten GHZ-5 jobs and implement the modular GHZ estimator. [Audit](../audits/STAGE_0.md) · [Derivation and validation](../research/STAGE_1.md)
- [x] Implement the full cluster projector, two-color witness, snapshot-based path search and parallel CZ preparation. [Tests](../../tests/test_cluster_two.py)
- [x] Archive Emerald pilots at 5, 10 and 15 qubits. Scores 0.90430, 0.73047 and 0.61816. One repetition per size, two jobs total. [Raw evidence](../research/README_CLUSTER.md)
- [x] Archive the Emerald results below. Preserve Cluster-20 as the confirmed baseline.
- [x] Compare [randomized stabilizers](../research/CLUSTER_SCALING.md) and [scheduling and redundant readout](../research/CLUSTER_TRADEOFF.md) offline. The simulated benefit of redundancy depends on gate duration.
- [x] Audit Bekzhan's LAGRANGE Cluster-5 counts, check both logical distributions on a mock star and export [job scores](../../results/processed/lagrange/cluster5_runs.csv) and the two-state draft. See [offline audit](../../src/cluster5_audit.py) and [regression tests](../../tests/test_cluster5_audit.py).
- [x] Reproduce the two Part 1 rows in a unified notebook. Keep the pilot selection caveats visible.
- [x] Resume Emerald scaling offline. Added the 22-qubit, 32,768-shot readout-reference plan and local simulator execution. All-zero/all-one fit two fitting patterns; alternating and 0011/1100 patterns are held out. No hardware submission is enabled.
- [x] Cluster-22 live result collected. Job `01a26d00-2b2c-7044-87ae-fca26b38ec47` returned 4,096 shots per basis at calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`. Even/Odd pass probabilities were `0.730713/0.739746`; score `0.470459`; individual lower limit `0.443415`. Result is inconclusive and archived.
- [x] Queue-optimized Cluster-22 diagnostic submitted and completed. Job `01a26d2d-1be5-730c-8dd8-489f987e2fe6` used one eight-circuit Emerald batch, 4,096 shots per circuit and calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`. Reference matches were `0.871582`, `0.713135`, `0.728516`, `0.830078`, `0.819824` and `0.694580`. Even/odd witness passes were `0.711914/0.709473`; score `0.421387`; lower limit `0.394343`. The batch did not certify entanglement.
- [x] Documented the difference between queue time and execution time. Batch submissions reduce separate submissions and can preserve a common calibration context, but do not guarantee faster queue entry.

## Merge readiness

This branch contains the Cluster-22 code, tests, raw evidence and processed summaries ready for PR/merge review. Before pushing:

1. Do not add the IQM token or local credentials.
2. Push the branch and open/merge the PR into `main`.
3. Publish the raw evidence paths through GitHub after merge.
4. Do not present Cluster-22 as confirmed entanglement; both live results are inconclusive.
5. Review the current snapshot and provider capacity before the next QPU submission.

### LAGRANGE Cluster-5 audit · 13 December 2026

Run `python -m src.cluster5_audit` from the repository root. This command reads the [pilot](../../results/raw/cluster5_lagrange_pilot_20261213-041730) and [nine follow-ups](../../results/raw/cluster5_lagrange_9reps_20261213-041920) archived by Bekzhan in 5bb38a5. It copies the existing [GHZ row](../../results/processed/ghz/ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_part1.csv) unchanged.

All ten distinct jobs used 2,048 shots per basis (40,960 total), six CZ gates and depth 14 per circuit. Both manifests agree on preparation hash `38abeedfc41c78e9`, setting hashes and logical readout order QB1, QB2, QB4, QB3, QB5. The manifests cannot establish calibration stability or independently reconstruct the submitted native circuits.

For each setting, count shots satisfying every stabilizer of that color. The two commuting projectors have joint projector onto the connected cluster state. Their intersection probability is at least the sum of their probabilities minus one. Fidelity above 0.5 excludes biseparable states under trusted measurements and a common preparation. XZXZX and ZXZXZ give pooled probabilities 0.78135 and 0.80225. No shots were discarded.

Mean score **0.58359**, sample SD **0.01708**, margin **4.89**. The pooled one-sided 95% Hoeffding lower limit is **0.57150** assuming independent shots. All ten individual limits exceed 0.5 without a simultaneous coverage claim. The draft includes the pilot (0.56885) because its protocol matches. Excluding it gives mean 0.58523 over nine jobs. This sensitivity check falls short of ten runs. Confirm whether continuation depended on pilot performance before submission.

### Emerald cluster evidence reviewed on 13 December

Each repetition used one job with two settings, 4,096 shots per setting, depth five and no SWAPs. Scores estimate a fidelity lower bound. Certification requires a lower confidence limit above 0.5 under the stated measurement and sampling assumptions.

| Qubits | Archive | Repetitions | Mean score | One-sided 95% lower limit |
|---|---|---:|---:|---:|
| 17 | [Pilot](../../results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) | 1 | 0.61035 | 0.58331 |
| 20 | [Pilot](../../results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) | 1 | 0.55273 | 0.52569 |
| 20 | [Confirmation](../../results/raw/cluster_confirmation/emerald20_v1/summary.json) | 10 | 0.54641 | 0.53786 pooled |
| 22 | [Pilot](../../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) | 1 | 0.47217 | 0.44512 |
| 24 | [Pilot](../../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) | 1 | 0.43701 | 0.40997 |

Cluster-20 used 81,920 fresh shots without mitigation or postselection. Sample SD was 0.01397 and margin was 3.32. Nine individual limits exceeded 0.5. Run 02 stayed in the analysis. The 22 and 24 pilots are inconclusive and do not establish a size ceiling.

## Bekzhan · Hardware, optimization and reporting

- [x] Set up connectivity, benchmark Garnet edges and compare naive versus optimized preparation through 20 qubits. Z endpoint population alone is a preparation diagnostic.
- [x] Implement [runner v2](../../src/hardware/runner_v2.py), [statistics](../../src/hardware/stats.py) and [Garnet preflight](../../results/processed/preflight_garnet.csv). Offline GHZ-20 uses 19 CZ gates without extra routing CZs.
- [x] Estimate GHZ-20 mitigation feasibility offline. The projected score near 0.564 assumes a simplified readout model. It is not a measured confirmation.
- [ ] **In progress:** verify provider limits and cost per batch. Verify the common prefix within each state and layout, then check wiring and returned shot counts. Stop on mismatch. The current runner warns on different preparation hashes.
- [x] Route [Cluster-5 on the star](../../src/hardware/cluster5_lagrange.py) and archive one pilot plus nine follow-ups. No duplicate series is planned.
- [x] Coordinate the offline readout-reference design with Solano. The 22-qubit plan uses fitting and held-out patterns plus the shared witness budget. Check existing job IDs before any retry. Keep failed attempts and original counts.
- [ ] Label population-only plots explicitly. Assemble final tables with sample SD, margins, provenance and separate processed rows. Check form and slides with the team.

## Current responsibilities and next steps

- **Bereke** — [GHZ-5 tomography](../../submission/PART_1_LAGRANGE.md) completed with ten fresh jobs beyond the pilot. Review the Part 1 form.
- **Bekzhan** — calibrate Garnet readout, compare a readout-aware GHZ-15 layout against the previous layout and plan a raw pilot. Investigate the dominant hardware error experimentally. Document the decision to continue after the pilot and check tomography cost and queue with Bereke. Save submitted circuits in QPY and returned calibration IDs for future jobs.
- **Solano** — finalize Cluster-5 and Cluster-20 certification notes, check the mathematical assumptions and review the two-state draft with the team. Compare Cluster-20 and Cluster-22 stabilizer failures from existing counts before proposing more Emerald jobs.

## Hardware optimization plan

Reuse the witness, parity checks and statistical analysis across devices. Recompute the physical layout, gate schedule and readout model for each backend and calibration. Keep the original raw series unchanged.

- [x] **Emerald diagnostics** — [compare physical stabilizer supports and calibrated readout](../research/CLUSTER_DIAGNOSTICS.md). The 22/24 pilots share 19 checks. No new hardware jobs were used.
- [x] Compare two 22-site paths under three gate noise scales. The ranking changes and the model underestimates Cluster-20.
- [x] [Test asymmetric readout offline](../research/CLUSTER_READOUT.md). The exact snapshot fails local consistency checks. No processed score is eligible for submission from this analysis. Cluster-20 remains the raw baseline.
- [x] Compare both unheralded assignment families offline. Both trigger local consistency flags. Prepare a [read-only historical metadata check](../research/CLUSTER_READOUT.md#measurement-definitions-and-historical-metadata).
- [x] [Verify historical Emerald metadata](../research/CLUSTER_READOUT.md#historical-metadata-verified-on-13-december-2026). All 28 sites default to measure.constant for ordinary measurement. Both rate families match the archived quality set exactly.
- [x] Review [historical pulse coverage](../research/CLUSTER_READOUT.md#job-and-pulse-metadata-review--13-december-2026). The new organization returned calibration data but no job definitions for the 11 matching IDs.
- [ ] Solano — repeat the read-only lookup in the original project. Check heralding, measurement overrides and wiring. Review the 22-site reference design with Bekzhan before scheduling hardware.
- [ ] **LAGRANGE follow-up** — revisit Cluster-5 independently of GHZ tomography. Use the six-CZ, depth-14 star circuit as the baseline. Check the latest calibration, compare leaf assignments and schedules offline, then verify both logical distributions, preparation hashes and wiring.
- [ ] **Hardware validation on each device** — after authorization, interleave the baseline and candidate at the same target size and shot budget. Change one factor at a time, log calibration IDs and compare raw witness scores, variability and per-generator failures. Report any mitigation separately and count reference shots in the budget. Claim an improvement only on devices where it was measured.

- [x] Audit the 16-site Garnet series. Retain the inconclusive result and all ten jobs.
- [ ] Review the half-credit proof independently and simulate alternative layouts at 16 sites.

## Remaining team priorities

- [x] Integrate PRs #5 and #8, rebuild both submission tables and run both notebooks offline.
- [ ] Verify links after publication, check the exact live form fields and approve the proposed 30/10 split before submission.
- [ ] Evaluate additional orthogonal states for flexibility and a calibrated GHZ-20 mitigation experiment if resources permit.
- [ ] Assemble the unified README, final presentation and Google Form submission with links to reproducible evidence.

Coordinate all QPU submissions to avoid duplicate jobs. Keep credentials and local working notes out of Git.
