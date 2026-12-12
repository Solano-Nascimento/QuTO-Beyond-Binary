# GHZ-13 modular Garnet pilot: frozen offline handoff

**Status:** Prepared on `feature/bereke-ghz`; zero QPU submissions. This is an offline IQMFakeGarnet circuit preflight, not a live calibration check. Bekzhan's `best_group(13)` result and `ghz_tree` implementation are pinned to PR #2 commit `87ce017044c8baa8054c88691f0f397a7a7ca92f`. The frozen group and edges come from `results/processed/ghz/bekzhan_pr2_preflight/ghz13_exact_circuit_reference.json`; no hardware optimization is rerun. Solano's unchanged `src.ghz_filter` supplies all 14 measurement settings and the estimator.

## Fixed budget and analysis

The existing 1,000-repetition-per-cell synthetic sweep, with **one-third Z allocation**, gives the following GHZ-13 `k=13` results. Each cell reports mean score ± sample SD and certification success rate using the direct one-sided 95% limit. These are models, not Garnet predictions.

| Synthetic model | 2,048 total shots | 8,192 total shots |
|---|---:|---:|
| No noise, rejected antisymmetric pair | .6002 ± .0142; 100% | .5998 ± .0072; 100% |
| 20% coherence attenuation | .5409 ± .0151; 51.7% | .5398 ± .0074; 99.6% |
| Independent 1% readout flips | .4940 ± .0148; 0% | .4939 ± .0076; 0.1% |

**Choose 8,192 total shots** for the first complete modular pilot: it halves the fixed confidence penalty from .040566 to .020283 and sharply improves certification under the modeled coherence attenuation. More shots do not repair measurement systematic error. The archived two-setting GHZ-13 score cannot be used to predict this modular score or supply its Z counts.

Freeze one matched run: `Z` gets **2,732** shots; each `E0` through `E12` gets **420** shots. Total: 8,192. All weights are 1. Each `E_j` has logical angle `pi*j/13` on every qubit, sign `(-1)^j`, and is implemented with `RZ(-angle)` then `H` before direct measurement. Run `estimate([Z,E0,...,E12], 13, 13, alpha=.05, logical_to_classical=range(13))` on the **new matched raw counts**. Certify only if `estimate.lower > .5`; with this fixed allocation, equivalently `estimate.score > .5202830291297882`. No post-selection or readout mitigation.

## Circuit gate

The ordered physical mapping is `QB2,QB3,QB4,QB5,QB6,QB7,QB8,QB9,QB10,QB13,QB14,QB15,QB19`, with logical qubit `i` measured into classical bit `i` (Qiskit bit 0 is rightmost in count strings). The offline preflight verifies a common native preparation prefix across all 14 settings, the exact 12 selected physical CZ links, **12 native CZ gates** per setting, zero SWAPs/routing, depth **10 for Z** and **11 for each E**, and a SHA-256 fingerprint for every complete native circuit. The individual fingerprints, physical-to-classical pairs and preparation-prefix hash are in `ghz13_modular_handoff.json`; the ordered compiled circuits are in `ghz13_modular_fake_garnet.qpy`. The QPY file is an offline reference, not a substitute for freshly compiled live-backend circuits.

Before a future submission, call `src.ghz13_modular_handoff.check_against_frozen(live_backend, frozen_manifest)` in the authenticated kernel. It must return without mismatch; retain its freshly compiled circuits for execution. Independently capture and review the current Garnet calibration ID/time, selected-qubit readout and coherence metrics, and the 12 CZ couplings. Abort if any mapping, circuit, fingerprint, prefix, calibration or shot-budget check fails. Do not rely on the historical calibration ID as current evidence.

## Bekzhan execution contract and resource estimate

Bekzhan's current `src/hardware/runner.py::submit_runs` accepts one scalar `shots` value for the entire batch and retranspiles circuits, so it cannot execute this unequal-shot, fingerprint-frozen protocol as written. Do not change that shared file in this branch. The handoff requires **two submissions for one matched run** using the freshly validated circuits: one `Z` circuit at 2,732 shots, then the 13 `E` circuits together at 420 shots each. Use `CircuitCompilationOptions(heralding_mode=HeraldingMode.NONE)` for both. Persist each job ID immediately, then each full raw histogram, returned shot count, actual submitted circuit fingerprint, calibration snapshot, backend timing and error status. Treat both jobs as one matched run only if the preparation and calibration context remain acceptable across them. Do not call the shared runner as it is.

After `validated_circuits, live_manifest = check_against_frozen(...)`, `unequal_shot_batches(validated_circuits, live_manifest)` supplies the two ordered `(circuits, shots)` batches to an executor without retranspiling. The helper has no submission capability.

Expected request: **2 QPU jobs, 14 circuit executions, 8,192 total shots, 98,304 CZ applications across requested shots**. The earlier two-setting GHZ-13 pilot used 2,048 shots and recorded 0.859606 QPU seconds. Linear shot scaling gives roughly **3.44 QPU seconds** here, before differences from 14 circuits and two jobs; actual time and credits are unknown until execution. Check project budget and job limits before release.

Reproduce the offline circuit artifact with `/opt/anaconda3/envs/lagrange/bin/python -m src.ghz13_modular_handoff`. The focused handoff tests use `tests/test_ghz13_modular_handoff.py`. Neither operation connects to Garnet or calls `backend.run`.
