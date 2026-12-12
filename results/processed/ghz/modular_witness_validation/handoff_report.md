# Modular GHZ witness handoff validation

No QPU jobs were submitted. Historical counts remain in `results/raw/ghz/`; all new Monte Carlo and fake-backend results are under `results/simulated/ghz/modular_witness_validation/`.

## Archived hardware

Solano's unchanged `src/ghz_filter.py` with `k=1` reproduces the original point score and plug-in standard error on every archived LAGRANGE GHZ-5, Garnet GHZ-10, and Garnet GHZ-13 job. Confidence penalties are kept separate: the historical rule uses two union-bound Hoeffding penalties; the modular rule uses one direct, one-sided Hoeffding penalty. The latter is smaller for identical counts, without changing the point estimate.

| Archive | Jobs | Mean score | Sample SD | Historical pooled 95% lower | Direct pooled 95% lower |
|---|---:|---:|---:|---:|---:|
| LAGRANGE GHZ-5 | 10 | .72861328 | .01203503 | .70177144 | .71150913 |
| Garnet GHZ-10 Tree | 10 | .59765625 | .01509378 | .57081441 | .58055210 |
| Garnet GHZ-13 Tree | 1 | .46191406 | N/A | .37703272 | .40782599 |

The LAGRANGE nine-follow-up-only mean is .72840712, sample SD .01274633. Its pilot has no `native_circuit_sha256` field; the nine follow-ups have the same recorded hash `14143f3a61080a5eb0e1de15d8432a850554471b6b93a72ee4368fac06f8961c`. Pilot influence on protocol selection is undocumented. Treat the ten-job result as exploratory until a prospectively fixed protocol is independently confirmed. Detailed counts, job IDs and penalties are in `archived_k1_comparison.json`; the separate Stage 0 audit is in `lagrange_audit.log` and `STAGE_0.md`.

## Mathematics and focused check

For `k`, Solano's filter uses `d=(-n) mod k`, weights `1` on `n-d` qubits and `2` on `d` qubits, and ordered measurements `Z,E0,...,E(k-1)`. It estimates `(P_Z+C_k-D)/2`, where `D` is the measured Z population of non-endpoint complementary pairs in the selected residue class. Each pair coherence has magnitude at most half its pair population by positivity of the corresponding 2-by-2 density-matrix minor. Subtracting `D` therefore makes the score a lower bound on GHZ fidelity. For `k=n`, only the GHZ endpoints remain and the score equals fidelity in expectation. Genuine `n`-partite entanglement is certified when a valid one-sided lower confidence limit exceeds 1/2, assuming trusted measurements and stable preparation across settings.

The explicit five-qubit pair `11000/00111` survives `k=4`. At mixture weight `q` with GHZ+ and relative pair phase `phi`, the exact values are `D=q`, true fidelity `1-q`, and filtered score `1-3q/2+q cos(phi)/2`. At `phi=0`, omitting `D` would overstate fidelity by `q/2`. Density-matrix tests cover `q=.2,.4,.8` and `phi=0,pi/3,pi`; `k=5` returns exact fidelity. All focused tests passed.

## Synthetic comparison

The seeded study calls Solano's unchanged estimator on 1,000 independent sufficient-statistic multinomial replicates per cell: `n=5,13,15`; `k=1,4,n`; budgets 2,048 and 8,192 *total* shots; half or one-third Z allocations; GHZ+, a biseparable endpoint mixture, and rejected/retained antisymmetric complementary-pair mixtures; no noise, 20% coherence attenuation, or independent 1% readout flips. These are abstract noise models, not Garnet fidelity predictions. The CSV and JSON contain every cell's mean, sample SD, one-sided penalty, measured-score coverage, state-fidelity coverage, certification rate and false-certification count. Analytic probabilities were checked against exact five-qubit Qiskit density matrices.

Selected `n=13`, 2,048-shot results (mean ± sample SD; certification rate):

| State/noise; Z allocation | k=1 | k=4 | k=13 |
|---|---:|---:|---:|
| Rejected pair, no noise; half | .1995 ± .0209; 0% | .5998 ± .0131; 100% | .5995 ± .0138; 100% |
| Retained pair, no noise; half | .1997 ± .0209; 0% | .2010 ± .0214; 0% | .5994 ± .0136; 100% |
| Rejected pair, 20% coherence attenuation; third | .1797 ± .0236; 0% | .5396 ± .0146; 11.2% | .5409 ± .0151; 51.7% |

At 8,192 shots with one-third Z and 20% coherence attenuation, `n=13` certification is 0%, 93.6%, 99.6% for `k=1,4,13`; `n=15` is 0%, 94.8%, 99.5% for `k=1,4,15`. The 1% readout-flip model drives the `n=13` filtered means to .4877 (`k=4`) and .4939 (`k=13`) at 8,192 shots, with at most .1% certification; `n=15` filtered means are .4767 and .4796, with 0% certification. This is a measurement-systematic failure case, not a way to infer physical state fidelity without a trusted measurement model.

Across all 432 cells, minimum observed coverage of the modeled measurement score by the nominal 95% lower limit was 98.7%; minimum coverage of modeled state fidelity was 99.1%. The largest false-certification count for the biseparable endpoint mixture was 6/1,000 in one cell. These Monte Carlo rates have sampling uncertainty. Half Z gives a smaller direct penalty for `k=1,4` (.05409 vs .05738 at 2,048 shots); one-third Z gives a smaller penalty for `k=n` (.04057 vs .04276). The same comparison at 8,192 shots is .02704 vs .02869 for `k=1,4`, and .02028 vs .02138 for `k=n`.

## Recommendation for Bekzhan

Use the full `k=n` filter as the **prospectively fixed primary** GHZ-13 or GHZ-15 certification analysis, with `Z,E0,...,E(n-1)` in that order. For `k=n`, all weights are 1, `E_j` has logical angle `pi*j/n` on every qubit and sign `(-1)^j`; the circuit implements the angle with `RZ(-angle)` then `H` before measurement. The exact ordered settings, mappings, shot vectors and native circuit expectations are saved in `recommended_measurement_protocols.json`. The saved fake Garnet preflight confirms a common native preparation prefix, direct mapping, no SWAPs and no routing: GHZ-13 uses 12 CZ and depth 10 for Z / 11 for each E; GHZ-15 uses 14 CZ and depth 11 for Z / 12 for each E. Verify live calibration and each submitted circuit again at execution time.

GHZ-13 uses Bekzhan's validated logical-order mapping `QB2,QB3,QB4,QB5,QB6,QB7,QB8,QB9,QB10,QB13,QB14,QB15,QB19`. The saved GHZ-15 candidate uses `QB1,QB2,QB3,QB4,QB5,QB6,QB7,QB8,QB9,QB10,QB11,QB13,QB14,QB15,QB19`. Evaluate GHZ-13 first because it needs fewer settings and is closer to its previous two-setting threshold; advance to GHZ-15 only after a fully matched modular run and live calibration review. Neither candidate has a hardware-validated modular score.

At 2,048 total shots, use 683 Z shots and 105 on each of 13 E settings for GHZ-13, or 683 Z and 91 on each of 15 E settings for GHZ-15. At 8,192 shots, use 2,732 Z and 420 per E for GHZ-13, or 2,732 Z and 364 per E for GHZ-15. `k=4` is an optional prespecified diagnostic, with half the shots on Z and the other half evenly across four E settings; it can miss retained pairs and must not silently replace the primary result. If reporting both as confirmatory, allocate the familywise alpha before collecting data, or call `k=4` exploratory.

Accept a run for certification only if all settings have matched preparation, physical mapping and calibration context, complete raw counts and shot totals, documented per-setting circuit fingerprints and job IDs, no post-selection or readout mitigation, and the direct one-sided 95% Hoeffding limit from `src.ghz_filter.estimate(..., alpha=.05)` exceeds .5. For a final repeatability claim, prespecify at least ten **complete**, independent matched runs and report their mean, sample SD and pooled confidence limit. Do not mix historical Z counts with newly acquired E counts. Existing GHZ-13 `k=1` data alone do not certify entanglement under either confidence rule.

Reproduce the offline artifacts from the project root using the working Python environment: `python -m src.ghz_audit`, `python -m src.ghz_filter_archive_validation`, and `python -m src.ghz_filter_handoff_study`. The fake-backend circuit preflight JSON records its exact mapping and native metrics; it is not live calibration evidence.
