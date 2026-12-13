# Next experiments after the Emerald reference batch

**13 Dec 2026 | [Current cluster handoff](../research/GARNET_CLUSTER.md#resume-here)** | Garnet Cluster-15 passed (half-credit lower 0.518218). Cluster-16 completed, inconclusive (0.481597). Both used ten fresh jobs. Do not rerun confirm16. Next review the proof and screen alternative 16-site paths offline.

**Correction · 13 December** — The 512-circuit Garnet request exceeded the 100-circuit cap. [Split only declined arms](../research/GARNET_CLUSTER.md#resume-here) and reuse controls. Check Emerald limits separately.

**13 December · Current step** — [Garnet follow-ups](../research/GARNET_CLUSTER.md) cover Cluster-14 confirmation, paired layout and CZ schedule comparisons, and random stabilizers at 14 and 17 sites. The operator reports all 15 jobs complete. Use the existing IDs. Redundant readout and combined optimization remain open. The Emerald sequence below records the earlier design.

**13 December 2026 · Integrated baseline `be12ede` · Proposal for team review**

**Update after the first pilot.** Cluster-20/21 via QB16 passed the screening rule below. Ten fresh Cluster-21 jobs were planned with the same two circuits and a new GME score. See [derivation, simulations, evidence and manual Cluster-22 command](../research/CLUSTER_PACKING.md). The original review and decision criteria follow for traceability. The submission totals below refer to the integrated baseline.

## What changed in PRs #11–15

| Evidence | Decision |
|---|---|
| [GHZ-5 tomography](../../submission/PART_1_LAGRANGE.md) · 10 fresh jobs, 243 settings × 512 shots per job, pilot excluded. Mean linear fidelity 0.794298, sample SD 0.005147, pooled lower 0.784736. | The Part 1 cross-check is complete. Compare it with the same jobs' two-setting witness (0.740039). The gap concerns estimators and cannot establish better preparation. |
| [LAGRANGE controls](../../submission/LAGRANGE_ERRORS.md) · 10 randomized blocks. QB4 had the largest marginal assignment errors. The model loss was 0.2252 against an observed deficit of 0.2789. | Both adjusted intervals for idle and driven loss include zero. Keep state preparation and measurement (SPAM) as a hypothesis. The model ratio of 80.7% cannot identify a causal fraction. |
| [Dedicated Mermin test](../../submission/MERMIN.md) · 10 fresh jobs. Mean 12.10625 and pooled lower 11.96942 exceed the conditional bound 8√2. | Six of 600 Holm-adjusted contrasts flag the QB5 X marginal. Keep the locality caveat beside the result. Device independence remains unestablished. |
| [Resonance results](../../submission/PART_2_RESONANCE.md) · Cluster-20 mean 0.546411, pooled lower 0.537859. GHZ-14 mean 0.568762, pooled lower 0.562348. | Keep every run including Cluster-20 run 02. GHZ-15/20 and Cluster-22/24 remain exploratory. |

The [Part 1](../../submission/PART_1.csv) and [Part 2](../../submission/PART_2.csv) exports reproduce from 100 distinct job IDs across eight rows. Seven fidelity series account for 70 repetitions and 1,571,840 shots. Modular GHZ-13/14 use two jobs per repetition. Mermin adds 81,920 shots separately. The 194,560 control shots and exploratory pilots stay outside these totals. Preserve the [pilot and provenance qualifications](../../submission/LIMITATIONS.md).

## Emerald evidence that changes the plan

All three 22-site acquisitions used the same path and returned the same calibration ID. The [paired pilot](../../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a), [witness-only job](../../results/raw/cluster/56de67f0abed4bce886b923366f5c3e4) and [reference batch](../../results/raw/cluster/182b04afb7c5406b8e17fd262341673b) each returned 4,096 shots per witness setting.

| Acquisition | Even pass | Odd pass | Raw score | Individual lower 95% |
|---|---:|---:|---:|---:|
| 22/24 pilot, 22-site pair | 0.73096 | 0.74121 | 0.47217 | 0.44512 |
| Witness only | 0.73071 | 0.73975 | 0.47046 | 0.44341 |
| References and witness | 0.71191 | 0.70947 | 0.42139 | 0.39434 |

Increasing shots alone shrinks the penalty but leaves the expected score unchanged. One acquisition of each design cannot establish a batching effect, a queue advantage or a time trend.

### Can the two reference patterns predict the other four?

Fit one error rate per site and prepared bit using the all-zero and all-one histograms. Multiply the corresponding 22 success probabilities to predict a perfect string. The four reserved patterns give the following retrospective check. Each pattern appeared once, so time and pattern can be confounded.

| Repeated pattern, q0 first | Predicted | Measured | Measured minus predicted, percentage points |
|---|---:|---:|---:|
| 0101 | 0.81200 | 0.72852 | −8.35 |
| 1010 | 0.76491 | 0.83008 | +6.52 |
| 0011 | 0.85430 | 0.81982 | −3.45 |
| 1100 | 0.72703 | 0.69458 | −3.24 |

**QB26 is the strongest lead.** With logical q8 prepared in 1, it returned 0 in 458/4,096 all-one shots (11.18%), 44/4,096 for 1010 (1.07%) and 421/4,096 for 1100 (10.28%). Eight of 88 site comparisons flagged after Holm adjustment. One of 84 adjacent-pair checks flagged. In 1010, QB26 and QB34 failed together 10 times versus 0.73 expected from the observed marginals.

This rules against using the two-pattern fit as a transferable correction here. Preparation, measurement, spectator states and drift are still confounded. In the batch there were 201 more rejected outcomes across both settings than in the witness-only job. Only 16 of that difference came from outcomes failing any check touching QB26 (461 to 477). The other 185 failed elsewhere while passing those checks. This partition of totals cannot attribute the loss to a faulty site. Retain all checks and all shots.

**Reproduction.** Use `interleaved_circuit_order` in the [batch manifest](../../results/raw/cluster/182b04afb7c5406b8e17fd262341673b/plan.json). Witness indices are 0 and 3. The generic `circuits` field has a different order. Reverse each count key to q0-first and compare each bit to the first 22 bits of the repeated pattern. For each held-out site, use two-sided Fisher tests on its error/success counts versus the matching fitted bit. Within each held-out pattern, test adjacent error indicators with two-sided Fisher tests on the 2×2 joint counts. Apply Holm at 5% separately to 4 × 22 and 4 × 21 tests. These exploratory screens assume independent shots. For the rejection split, intersect each failed set from [syndromes](../../src/cluster_diagnostics.py) with logical centers {7, 8, 9} and count each shot at most once.

## Equal-shot simulations

Each cell is the mean of five simulated **individual lower limits** at 8,192 shots per repetition. Parentheses give the number above 0.5. Two colors bound fidelity through joint passes. Random stabilizers estimate it from signed Pauli terms. Their raw scores measure different quantities.

| Layout | Two colors, 2 × 4,096 | Random, 512 × 16 | Random, 1,024 × 8 |
|---|---:|---:|---:|
| Archived 20 | 0.45548 (0/5) | 0.52761 (5/5) | 0.55691 (5/5) |
| Archived 20 plus QB54 | 0.43023 (0/5) | 0.50344 (3/5) | 0.53357 (5/5) |
| Archived 22 | 0.40054 (0/5) | 0.49510 (1/5) | 0.53147 (5/5) |

Use the [Emerald model](../../src/cluster_emerald.py) for calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`, parallel CZ and [the sampling procedure](../../src/cluster_random.py). Use the explicit paths above instead of recomputing the 21-site path with `choose`. For each size n and circuit count k, use the two integers from `SeedSequence([42, n, k, rep]).generate_state(2)` for setting selection and Aer sampling, respectively, with rep 0–4. Use Aer stabilizer, one thread and the second seed for the two-color arm. The local calibration export is required to reproduce the model.

The simulated two-color **mean score** at 20 is 0.48252 versus 0.54641 measured. The [assignment model](../research/CLUSTER_READOUT.md) also fails consistency checks. Five draws of the experiment give no reliable hardware success probability. A fake-backend compilation of the first 1,024-draw Cluster-22 set found one preparation prefix, direct wiring, depth five and 21 CZ gates per circuit. Live payload limits, minimum shots, cost and timing remain unknown.

## Proposed sequence

## Latest scientific priority · 13 December 2026

The 15/16/17 screen completed as one job. It certified the 15-qubit control with half-credit (lower `0.513850`) and was inconclusive at 16/17. Keep 15 as the positive control and do not rerun the candidate 16/17 paths as standalone confirmations without a new layout hypothesis.

Offline graph-state generalization is now implemented. It should be extended only with prospective proofs and simulations before hardware: bipartite graph-state two-color measurement, arbitrary graph-state randomized stabilizers and the linear-only half-credit packing rule are separate methods.

For flexibility, add a prospective orthogonal-state matrix: exact target, circuit, Hilbert-space dimension, pairwise overlap, witness, layout, shots and calibrated acquisition block. Do not report GHZ and cluster as orthogonal without this definition. Optimize and test one orthogonal target set offline before requesting hardware.

1. Use the completed Cluster-15 Garnet half-credit result as the positive control.
2. Do not rerun the completed Cluster-16 layout. If testing 16 again, use a candidate with a different physical path.
3. Before any new confirmation, run the offline 15/16/17 layout screen.
4. Keep Emerald 21 separate. It has five complete local runs and run 06 submitted only. Retrieve or verify run 06 before deciding whether to continue.
5. The first hardware pilot should be a 15/16/17 matched batch of six circuits, 4,096 shots each, if team review approves it. This is a scale screen, not a confirmation series.

### 1. Check the experiment definition before spending credits

Solano and Bekzhan should align [the batch planner](../../src/cluster_emerald_readout.py) with the submitted order and use a single explicit layout for simulation, compilation and scoring. The dry-run `plan()` selects a different path from `prepare_batch()`. Add regression checks for identical ordering, layout, common witness prefix, returned calibration and rejection of permuted results. Preserve the original manifests. The existing [pilot CLI](../../src/cluster_pilot.py) also reselects paths by size, so its default 21-site output would answer a different question.

### 2. First hardware candidate for scale · one matched 20/21 pilot

Keep QB54 as the original simulation baseline and compare it with QB16 before freezing the pilot. The [confirmed path](../../results/raw/cluster_confirmation/emerald20_v1/run_01/plan.json) ends at QB24 and QB53. An extension at either end preserves 19 of 20 physical generator supports. The historical 22-site path shares only ten with Cluster-20.

**IQM dashboard check · 12 December 2026, 06:15 GMT+1.** The supplied Emerald *Initialization error* screenshot shows QB54 at 2.49%. Its 48 qubit labels and the tooltip match `characterization.model.QB{n}.init_error:herald=measure.constant:measure=measure.constant` in the [archived quality metrics](../../results/processed/ghz/emerald_modular_preflight/quality_metrics.json). QB54 is 2.488896% in this series and 0.552250% in the separate `measure_fidelity.shelved_constant` series. The [dashboard data](../../results/processed/cluster_diagnostics/emerald_initialization_20261212.csv) come from the original quality export for calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`. Values are percentages and reported uncertainties are in percentage points. Missing values for QB5, QB6, QB9, QB22, QB43 and QB46 remain blank. QB22 and QB43 are on the confirmed path.

| Candidate | Connect to | Initialization error (%) | Uncertainty (pp) | Assignment error (%) | Added CZ error (%) | Ramsey T2 (µs) |
|---|---|---:|---:|---:|---:|---:|
| QB16 | QB24 | 0.107 | 0.046 | 1.95 | 0.276 | 7.07 |
| QB23 | QB24 | 0.492 | 1.827 | 1.13 | 1.537 | 4.37 |
| QB52 | QB53 | 2.764 | 0.211 | 2.75 | 0.118 | 15.25 |
| QB54 | QB53 | 2.489 | 0.169 | 1.93 | 0.163 | 16.43 |

Assignment uses unheralded `measure.constant`. The initialization estimate depends on a heralding model. Its transfer to these unheralded circuits is unverified and it may overlap with assignment error. Avoid adding both as independent losses. Compare QB16 and QB54 with and without a separate initialization term as a sensitivity check. QB16 has the lowest initialization estimate, while QB54 has a lower added CZ error and longer T2.

For QB16 or QB23, reverse the original 20-site list before appending the new site, and remap the physical checks accordingly. For QB52 or QB54, append directly. This preserves the original even and odd CZ edge groups. All four layouts compiled offline with [prepare](../../src/cluster_pilot.py) on IQMFakeAphrodite with 20 CZ gates, depth five and zero SWAPs per setting. Select one extension before running the four-circuit pilot. Recheck the live calibration, edge and wiring.

The value of this pilot is a controlled comparison with just four circuits. The simulated score at 21 with QB54 (0.45728) falls below threshold, and the same model understates Cluster-20 by 0.06389. Do not add that discrepancy to the 21-site prediction. If the budget cannot cover a fresh series after a successful pilot, prioritize the existing submission.

* Request one exploratory job with four circuits × 4,096 shots = **16,384 shots**. Freeze the order of the two colors and sizes before acquisition. Analyze the two sizes separately. Record shared and endpoint failures.
* For screening, require the 20-site control's individual lower limit to exceed 0.5 and the 21-site raw score to exceed 0.5085521. The latter is the score needed for the planned ten-job pooled rule at unchanged mean. An individual 21-site certificate requires a score above 0.5270440. A passing screen only motivates confirmation.
* If the control fails, investigate calibration or drift. If only the extension fails the screen, stop the two-color expansion. If both pass and resources allow, freeze 21 as the primary target and collect **ten fresh jobs × 8,192 = 81,920 shots**, excluding the pilot. Require the pooled one-sided lower limit above 0.5. Report mean, sample SD, challenge margin and every repetition.

### 3. Separate options for diagnosing or extending Cluster-22

* **Diagnose the pattern effect.** Hold QB26 at 1 and vary its three measured physical neighbors QB18, QB25 and QB34 over all eight combinations. Keep the other bits fixed. Use two independently shuffled blocks of eight patterns × 1,024 shots, **16,384 shots** total. Contrast QB34 = 1 versus 0 at matched QB18 and QB25 values, averaging the four differences equally within each block. Check replication across blocks. This screens for spectator dependence in SPAM. It cannot separate preparation from readout.
* **Change the witness.** If the backend accepts the batch and the cost is justified, propose one exploratory **1,024 × 8 = 8,192-shot** job on the archived 22-site path. Preserve every mask, sign, duplicate and identity draw. Require raw signed mean above 0.5764921 for an individual lower limit above 0.5. Validate X/Y rotations and their context sensitivity before drawing a hardware conclusion. For confirmation, freeze a fresh unscreened mask list independent of the pilot and repeat it for ten jobs. Average each mask position across jobs first. The conservative penalty remains `sqrt(2 ln(20) / 1024)` because there are only 1,024 independent draws.

Choose the primary confirmation before seeing fresh confirmation data. If seeking a joint claim over several targets, allocate the error probability in advance and recompute thresholds. Keep the stated limits per series otherwise.

### 4. Other tracks and submission

* **Bereke** can use the existing tomography archive to vary one spectator basis at a time while keeping QB5 in X. Compare against the shuffled Mermin data, accounting for the fixed tomography order. Keep any result exploratory.
* **Bekzhan** can compare GHZ-15 layouts offline at the same 8,192 shots. The existing pilot scored 0.50985 with lower 0.48957. For flexibility, review [the four orthogonal Garnet targets](../../submission/FOLLOW_UP.md) separately. Their proposed 40 jobs and 81,920 shots require a cost check. Different register sizes do not demonstrate orthogonality.
* **Team** should prioritize scale under the proposed 30/10 Part 2 split, subject to team approval. Verify the form and judge access to the canonical notebooks and CSVs. Preserve a submission-ready baseline even if every pilot is inconclusive.

For any live work, verify the project, balance, tariff, queue, provider limits and outstanding jobs with the authorized operator. Obtain explicit approval for each budget. Archive native circuits, preparation hashes, wiring, calibration IDs, timestamps, requested and returned shots, raw counts and failures. Stop on mismatch, ambiguous dispatch or incomplete return. Never retry automatically. Keep raw and processed estimates separate.
