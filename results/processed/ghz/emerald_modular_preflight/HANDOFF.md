# Emerald modular GHZ scaling handoff

**Branch:** `feature/bereke-ghz`. **Hardware actions:** read-only backend/calibration queries and transpilation; zero QPU jobs. The completed Garnet GHZ-13 modular pilot remains in `results/raw/ghz/ghz13_garnet_modular_pilot_20261212T184411Z_01bdf957/` (two jobs, score .609275, direct 95% lower .588992). No later GHZ-13 confirmation-run archive or job IDs were found locally, in the active kernel, or on the remote branch tip checked read-only. Their status cannot be verified without the job IDs or result directory; no existing result was altered.

Emerald is online at calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f` (created 2026-12-12 05:15 UTC). The backend's pinned calibration matches the current default. It exposes **53 active qubits and 83 couplings in one connected component**. Calibration includes a QB5 readout metric, but QB5 is absent from the live backend; GHZ-54 is therefore unavailable.

The candidate trees use Bekzhan's unchanged `best_group` and `ghz_tree` functions from PR #2, fed with current IRB CZ calibration fidelities. His published edge scores were experimental Garnet Bell-pair results, so these Emerald selections are **calibration heuristics**, not independently benchmarked Emerald layouts or fidelity predictions. Bekzhan should benchmark/approve the Emerald edge scores and mappings before any execution. The full logical-order mappings, selected links, all setting fingerprints, calibration metrics and QPY files are in `emerald_modular_preflight.json`, `quality_metrics.json`, and `ghz{20,30,40}_emerald.qpy`.

| Size | Settings | Mapping (logical order) | CZ/setting | Depth Z / E | Routing | Min IRB CZ | Min readout | Min T2 |
|---|---:|---|---:|---:|---|---:|---:|---:|
| 20 | 21 | QB3,4,7,8,9,10,12,13,16,17,18,19,20,21,24,25,26,33,34,42 | 19 | 16 / 17 | 0 | .99713 | .9740 | 7.07 µs |
| 30 | 31 | QB3,4,7,8,9,10,12,13,15,16,17,18,19,20,21,24,25,26,28,29,33,34,41,42,47,48,49,52,53,54 | 29 | 18 / 19 | 0 | .99698 | .9678 | 1.67 µs |
| 40 | 41 | QB3,4,7,8,9,10,12,13,15,16,17,18,19,20,21,22,24,25,26,28,29,30,31,33,34,38,39,41,42,44,45,46,47,48,49,50,51,52,53,54 | 39 | 26 / 27 | 0 | .99697 | .9467 | 1.67 µs |
| 54 | — | Unavailable: only 53 active qubits | — | — | — | — | — | — |

For `k=n`, use Solano's unchanged estimator with ordered matched settings `Z,E0,...,E(n-1)`, unit weights, angle `πj/n` on every logical qubit for `E_j`, sign `(-1)^j`, no post-selection or readout mitigation. The prospective **8,192-shot** allocation holds one-third approximately on Z and equal shots on each E, allowing two scalar-shot batches if Emerald permits that many circuits per job:

| n | Z shots | Each E shots | Direct 95% penalty | Certify only if score > | Requested CZ applications |
|---|---:|---:|---:|---:|---:|
| 20 | 2,732 | 273 | .02028303 | .52028303 | 155,648 |
| 30 | 2,732 | 182 | .02028303 | .52028303 | 237,568 |
| 40 | 2,752 | 136 | .02028334 | .52028334 | 319,488 |

The confidence rule is the direct one-sided Hoeffding limit from `src.ghz_filter.estimate(..., n, k=n, alpha=.05)`, with genuine multipartite entanglement certified only if its lower limit exceeds .5. Each complete run requests two QPU jobs and `n+1` circuits, subject to Emerald's batch-size limit, which the backend does not advertise. Duration and credits cannot be inferred reliably from Garnet timing and are not quoted as a hardware forecast.

**Recommendation:** begin with GHZ-20 after Bekzhan validates its Emerald group and the batch limit. Its selected readout minimum and T2 minimum are stronger than those of the larger candidates, and it has fewer settings and shallower circuits. Stop before submission if calibration, selected couplings, mapping, fingerprints, common preparation, direct bit wiring, `n-1` CZ or zero-routing checks fail. During a run, stop on a missing job ID, incomplete counts, shot mismatch, calibration change or job failure; retain every available raw record and never auto-resubmit. Do not advance to GHZ-30 if a complete GHZ-20 run fails the fixed 95% certification criterion; reconsider GHZ-40 only after GHZ-30 succeeds and cost is acceptable. GHZ-54 requires a backend with at least 54 active connected qubits.
