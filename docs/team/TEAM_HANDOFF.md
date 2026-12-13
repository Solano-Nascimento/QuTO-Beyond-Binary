# IQM challenge | GHZ and hardware handoff

**13 Dec 2026 | Evaluator notebooks.** Share [Part 1](../../notebooks/part1_lagrange.ipynb) and [Part 2](../../notebooks/part2_resonance.ipynb) after publishing the commit. Each includes saved outputs and runs from embedded measurement summaries. A checkout adds an optional recount from archived histograms. Part 2 reports 22 sites with randomized readout and 21 with fixed settings. The 21-row table is in the notebook and in the [review CSV](../../submission/final_review/PART_2_candidate.csv). The original PART_2.csv covers ten rows only.

**13 Dec 2026 | [Final data and decision rule](../../submission/final_review/README.md)** Emerald Cluster-22 confirmed with 960 fresh random stabilizer draws across ten jobs. Mean 0.620573, pointwise lower 0.541572. Eight Garnet targets and both Emerald grids confirmed. All acquisitions complete. Older queue instructions below are historical.




**13 Dec 2026 · Latest offline review** — Half-credit passed 23 focused cluster/packing/layout tests. Emerald 21 has five complete local runs and no run 06 counts; run 06 ID is `01a26d65-9476-7178-9377-2e19bde4ce6e`. Do not submit or duplicate it. A one-job Garnet 15/16/17 scale screen is prepared offline with six circuits and 24,576 shots.

**Live preflight complete** — Garnet 15/16/17 compiled at calibration `07812df3-2b4e-485c-869d-c38f5e4afb33`. The one-job screen has 6 circuits and 24,576 shots, with no routing CZ for 15, 16 or 17 qubits. `--live` means live native preflight only; `--submit` already enables the live connection and asks for manual confirmation. Use `--submit` only after team approval.

**One Garnet screen completed** — Job `01a26dac-e5ed-70bb-8bcb-47bcef32887d` was collected. Confirmed15 half-credit certified (`0.540894`, lower `0.513850`) while candidates 16/17 did not. Preserve [raw counts](../../results/raw/garnet_scale15_16_17_20261213-053253/job_000_rep00.json) and [scores](../../results/raw/garnet_scale15_16_17_20261213-053253/scores.json). Future `--submit` calls use immediate submission/collection.

## Next chat | Solano

Read the linked guide first and check current files before relying on this snapshot. Respond in Portuguese and keep team documents in English. The usage reset mentioned by the operator concerns Codex, not IQM credits. Minimize redundant polling. The operator runs all live scripts and enters the token manually. Do not open terminals, submit or collect live jobs on their behalf. Run analysis and simulation locally. Keep raw records, processed scores and simulations distinct. Update these handoff notes, progress, experiment plan, experiment index and research log after every batch. Local changes may still be uncommitted. Do not discard other contributors' work.

The immediate goal is to verify the GHZ analysis offline and prepare a reproducible hardware plan. Bereke owns the witness and proof. Bekzhan owns compilation, execution records and statistics. Solano owns the linear cluster state and its certification.

## Start here


**13 December 2026 · Cluster track** — Read the [Garnet acquisition log and resume instructions](../research/GARNET_CLUSTER.md) first, then [team progress](TEAM_PROGRESS.md) and [the experiment plan](EXPERIMENT_PLAN.md). The operator submits and collects manually. Reuse the archived IDs. Record each new batch with date, owner, backend, layout, calibration, job and shot counts, raw path, decision rule, outcome and exact next command. Update this page, team progress and the experiment index together. Keep the submission tables separate from exploratory results.

The offline reports [Stage 0](../audits/STAGE_0.md) and [Stage 1](../research/STAGE_1.md) were produced against 9d446b5. The upstream snapshot e81b196 also contains Garnet results and shared hardware tools. Re-run the checks after integrating both lines of work. The original GHZ baseline lives in `src/ghz_witness.py`. Preserve its historical confidence rule and keep the raw archive unchanged.

Use a Python 3.12 environment with Qiskit, Aer, the IQM adapter, NumPy and pytest. The local validation used Qiskit 2.1.2 and Aer 0.17.2. Run from the repository root with the environment activated.

```sh
python -m pytest -q tests
python -m src.ghz_audit
python -m src.ghz_filter_study
```

These three commands run offline. Test counts depend on the branches present. Avoid running all cells of hardware notebooks. The shared runner at e81b196 submits jobs when called with a live backend. No new QPU execution is authorized by this handoff. Keep tokens and credential files out of Git.

## Bereke | GHZ proof and validation

1. Reproduce the archived LAGRANGE result from the manifest. Expect ten unique jobs including one pilot, 10,240 shots per basis, mean 0.72861328, sample SD 0.01203503 and historical pooled lower limit 0.70177144. Flag the missing pilot circuit hash and undocumented pilot selection. The nine follow-ups alone average 0.72840712.
2. Review [the modular estimator](../../src/ghz_filter.py) against the original Z/X witness. On identical counts use `estimate([z_counts, x_counts], n=5, k=1).score` and compare against `estimate_witness(z_counts, x_counts, 5).fidelity_lower_bound`. Compare scores separately from confidence penalties.
3. Review the proof in Stage 1. In the synthetic example the true fidelity is 0.6. Both larger filters reject the chosen contaminant. Add a case where k=4 retains an unwanted pair, e.g. 11000 and 00111 in Qiskit display order for n=5. Their weighted sums are 4 and 4. Verify that subtracting D prevents overestimation. Vary phase and mixture weight.
4. Compare k=1, 4 and n on the same simulated states at 2,048 and 8,192 total shots per repetition. Hold layout, noise and the direct confidence rule fixed. Compare 50% and one-third Z allocations separately. Report mean, sample SD, coverage, fraction above threshold and failed cases. Keep this table under simulated results.

**Deliverable:** a reproducible notebook or script, tests and a short recommendation identifying when the extra settings help. Give Bekzhan the ordered settings, shot vector, chosen n and k, and acceptance checks before requesting any run.

## Bekzhan | Hardware, data and statistics

1. Review `notebooks/hardware_results.ipynb` as source and inspect the two Garnet ten-run directories under `results/raw/naive_vs_optimized_garnet*`. The notebook summarizes endpoint population P_Z. Label these as preparation diagnostics. Even a classical 50/50 mixture of the endpoints gives P_Z=1. A GHZ witness also needs phase-sensitive measurements. Never combine unmatched historical Z counts and newly acquired equatorial counts without a justified common-state model.
2. Build an offline preflight using a fake backend. Pass `list(circuits(create_ghz(n), k))` to the transpiler, preserving Z, E0, ..., E(k-1). Check equal native preparation prefixes through the barrier, final logical-to-classical mapping, CZ count, SWAPs and depth for every basis. The five-qubit Adonis reference used initial indices [2,0,1,3,4], four CZ gates and depths 7/8 for Z/equatorial. Re-evaluate the layout for Garnet.
3. Review `src/hardware/runner.py` before integration. It accepts a single shots value and writes to `data/<name>`. Design a dry run for unequal shots, explicitly group jobs by shot count if necessary, and map each result to a repetition and setting. Preserve raw counts, requested/returned shots, IDs, timestamps, calibration, heralding, physical and classical maps, weights, angles, signs and preparation hashes. Keep failures. Never reuse an experiment directory.
4. Check `src/hardware/stats.py` against the submission headers. Use one witness score per complete independent repetition. Report sample SD with ddof=1 and margin (mean - 0.5)/SD for this witness. Flag zero SD as undefined. Keep processed rows separate. Confirm the form and rules before submission.
5. For the readout discrepancy, propose interleaved reference patterns 00000, 11111, 01010, 10101 with 00110 and 11001 held out. Compare single and joint probabilities over time. Do not apply a correction based solely on the archived SSRO snapshot.

**Deliverable:** an offline layout comparison, a validated mock run record, and a costed plan listing backend, settings, shots, jobs, estimated credits and stop conditions. Share the record format with Solano so cluster measurements can use the same storage.

### Status (Bekzhan, 12 Dec, evening)

- [X] `stats.py` updated: exact submission headers for Part 1 / Part 2, sample SD (ddof=1),
  margin = (mean - 0.5) / SD, margin marked "undefined" when SD = 0, warning below 10 runs,
  processed rows kept separate.
- [X] `runner_v2.py`: dry run by default, unequal shots per setting, jobs grouped by shot count,
  new folder per experiment (never reused), failures kept, full records
  (job IDs, timestamps, requested/returned shots, virtual→physical and clbit→physical maps,
  prep and circuit hashes).
- [X] Mock run record on Garnet: GHZ-5 Z/X on qubits [7, 8, 9, 14, 18] — identical prep hash,
  4 CZ, 0 routing CZ, depth 7/8 (matches the Adonis reference). Folder:
  `results/raw/dryrun_ghz5_test_20261212-232209/`. No jobs submitted.
- [ ] Garnet results in `hardware_results.ipynb` relabeled as **preparation diagnostics**
  (P_Z only, not an entanglement proof).
- [X] Offline preflight of Bereke's `circuits(create_ghz(n), k)` on Garnet — done: `python -m src.hardware.preflight` → `results/processed/preflight_garnet.csv`. With a fixed hardware-aware layout the preparation is identical in all Z/E bases (default star/tree layouts are not); GHZ-20: 19 CZ, 0 routing CZ.
- [ ] Costed plan (backend, settings, shots, jobs, credits, stop conditions) — waiting for
  credit costs and CZ duration from the IQM mentor.
- [ ] Readout reference patterns — Bekzhan and Solano should review the [Emerald reference design and stop conditions](../research/CLUSTER_READOUT.md). The archived assignment model fails local checks. The proposed 32,768-shot diagnostic includes references and both witness settings. No submission is authorized by this plan.
- [X] Role agreed: Bekzhan submits all hardware jobs through `runner_v2`
  (dry run first, full records, no duplicates); Bereke runs the witness analysis.
- [X] GHZ-20 Emerald pilot (run by Bereke): P_Z = 0.519, score 0.377,
  95% lower bound 0.357 < 0.5 → not certified; this configuration will not be repeated.
- [x] Readout-mitigation feasibility for GHZ-20 Emerald (offline, no credits): mean assignment
  error 1.48%; readout keeps 74% of endpoint shots and 55% of parity contrast. Mitigated estimate:
  score 0.377 -> 0.564, penalty 0.020 -> 0.034, single-run lower bound ~0.53. Feasibility only
  (symmetric/independent model, calibration 15 h old). Recommendation: raw GHZ-15/16 first,
  then a GHZ-20 pilot with same-job calibration if budget allows.
- [ ] Safer raw path above GHZ-13: GHZ-14/15 on Garnet or GHZ-15/16 on Emerald.
- [ ] Emerald limits (circuits per job, shots) and credit cost — checking on Resonance.

- [x] GHZ-14 Garnet, modular witness k = 14, raw: 10 independent repetitions (pilot + 9),
  mean 0.5688, SD 0.0118, margin 5.83, all single-run lower bounds > 0.5 (min 0.5300).
  Layout QB2-QB11, QB13, QB14, QB15, QB19, root QB4; 13 CZ, 0 routing, depth 11/12.
  Data: results/raw/ghz14_garnet_modular_pilot_20261213-024606 and
  results/raw/ghz14_garnet_modular_9reps_20261213-030301.
  Pending: official pooled bound and certification by Bereke.
- [x] GHZ-15 Garnet modular pilot: score 0.5098, single-run lower 0.4896 - inconclusive, kept
  (results/raw/ghz15_garnet_modular_pilot_20261213-022850).

- [x] Provider limits (IQM mentor): up to ~1,000,000 shots and 10,000 circuits per job.
  All our batches (max 21 circuits, 2,732 shots) are far below. Z and E stay in separate
  jobs because a job carries one shot count. Credit cost per job: still unknown.

## Joint review before hardware

Agree on the target, witness, threshold, layout, allocation and confidence rule in advance. For confirmation plan at least ten independent runs and request explicit authorization for the budget. The ten LAGRANGE records support only the original Z/X analysis. The modular study is synthetic. For the second state family, Solano will compare the full cluster stabilizer expansion with a two-setting graph witness. Keep state-specific scoring separate even when measurement storage is shared.

## Bereke Progress Update

GHZ Entanglement — Progress Update

Implemented and validated the original two-setting GHZ entanglement witness.

Certified GHZ-5 on LAGRANGE with a mean score of 0.7286 over 10 independent runs.

Certified GHZ-10 on Garnet with a mean score of 0.5977 over 10 independent runs.

Compared Star, Chain and Tree architectures and investigated noise sensitivity through simulations up to 50 qubits.

Integrated Bekzhan’s hardware-aware optimization and validated Solano’s modular witness through 432,000 synthetic repetitions and 27 focused tests.

Successfully certified GHZ-13 on Garnet using the modular witness: mean score 0.6013, SD 0.0100, margin 10.12, with all 10 independent repetitions certified.

Tested GHZ-20 on Emerald, obtaining a witness score of 0.3769. Certification was unsuccessful.

All experimental results were obtained without post-selection or readout mitigation. Raw counts, job IDs, calibration records and statistical analyses are preserved.

## Bereke Progress Update --

Here are the requested GHZ-20 Emerald pilot parameters:

- P_Z = 0.5186676427525623
- coherence_filter = 0.2351648351648352
- Residue D = 0.0
- Modular witness score = 0.37691623895869875
- Direct 95% lower bound = 0.3566332098289105
- Calibration ID: b578d9a8-71ee-43aa-84aa-603f88a4775f

Physical mapping in logical order:
QB3, QB4, QB7, QB8, QB9, QB10, QB12, QB13, QB16, QB17, QB18, QB19, QB20, QB21, QB24, QB25, QB26, QB33, QB34, QB42.

Readout assignment errors in the same order:
[0.0150, 0.0123, 0.0089, 0.0119, 0.0104, 0.0183, 0.0087, 0.0217, 0.0195, 0.0135, 0.0075, 0.0260, 0.0209, 0.0143, 0.0091, 0.0107, 0.0153, 0.0169, 0.0137, 0.0208]

The full report includes asymmetric readout probabilities and calibration metadata:

results/processed/ghz/ghz20_emerald_and_ghz15_garnet_handoff.md

Branch: feature/bereke-ghz.

The archived calibration predates the experiment by approximately 15 hours, so it should only be used for offline feasibility analysis, not final mitigated certification.
