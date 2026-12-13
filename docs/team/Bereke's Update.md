## Bereke's Update

### Offline submission review

Reproduced both official tables from archived counts and checked the eleven supplemental rows separately. Added Part 1 derivations, native circuit views, uncertainty plots and diagnostic contrasts. The reconstructed Cluster-5 diagrams match archived metrics but differ in hash. Clarified the two Cluster-22 protocols and missing Cluster-14 evidence. Both notebooks executed and 51 focused tests passed. No hardware activity or changes to the archive and official tables.

### P0.4 · Part 2 final evidence

Merged approved PRs #21 and #22 and used 8cf57a0 as the integration base. Added the verified Cluster-15 result. The official table contains ten rows and 90 unique jobs. Cluster-14 lacks its raw archive. Cluster-16 and Cluster-22 missed their pooled thresholds. Both Part 2 notebooks reproduce the canonical CSV offline. No hardware activity. The proposed 30% scale and 10% flexibility split remains pending team approval.

### P0.3 · Part 1 final evidence

Rebuilt five organizer rows from 50 archived jobs. Reproduced the separate idle/CZ and product-reference controls and the paired timing comparison. Both offline notebooks executed. The optimized Mermin lower limit is 11.738167 and the signed QB5 contrast fell 55.42%. [Part 1 assessment](../../submission/PART_1_LAGRANGE.md) supports Level 4 and submits conditional Mermin evidence for Level 5 review. Locality and dominant error attribution remain unresolved. No hardware activity.

### Earlier GHZ deliverables

Committed and pushed the verified GHZ deliverables to `feature/bereke-ghz` as **`930deac`**. I verified the remote branch points to that commit. No branches were merged or rebased, and no QPU jobs were submitted.

The 56-file commit adds the GHZ-10 ten-run raw archive and separate Star baseline, the LAGRANGE [pilot hash audit](../../results/processed/ghz/lagrange_pilot_hash_audit/FINDINGS.md), updated [GHZ documentation](../research/GHZ_CERTIFICATION.md), the [reconciliation report](../../results/processed/ghz/RECONCILIATION_REPORT.md), and a prepared [PR description](../../results/processed/ghz/INTEGRATION_PR_DESCRIPTION.md).

The [offline submission notebook](../../notebooks/ghz_submission_reproduction.ipynb) executed all 5 code cells with zero errors and reproduced the official values from archived counts. The [Part 1](../../results/processed/ghz/GHZ_PART1_SUBMISSION.csv) and [Part 2](../../results/processed/ghz/GHZ_PART2_SUBMISSION.csv) GHZ-only CSVs use the respective official headers and contain only ten-run confirmations. **11 focused modular tests and 4 Z/X witness tests passed.** The normal pytest invocation remains affected by the existing environment mismatch; no dependencies were changed.

Bekzhan’s archived GHZ-15 pilot independently recomputed to score `0.509848545792909` and direct 95% lower bound `0.4895655166631207`. It is documented as an **uncertified single pilot**, alongside GHZ-20, and excluded from the submission rows.

The remaining integration work is team review of the prepared PR, shared cross-state CSV assembly, and resolution of pre-existing local edits to `notebooks/ghz_resonance.ipynb` and `src/ghz_experiments.py`. The LAGRANGE pilot-selection caveat remains in the documentation.


-----

GHZ reconciliation and submission preparation are complete.

Branch: feature/bereke-ghz
Commit: 930deac

Delivered:
- Verified raw experimental archives and statistical results.
- Mathematical GHZ proof and experimental limitations.
- Recovered LAGRANGE pilot circuit fingerprint.
- Offline reproducible submission notebook (5/5 cells executed successfully).
- Official Part 1 and Part 2 GHZ submission CSVs.
- Reconciliation report and integration PR description.
- All 15 focused witness tests passed.

Bekzhan's GHZ-15 pilot was independently verified: score 0.5098485, lower bound 0.4895655. It remains an uncertified pilot and is excluded from the confirmation tables.

The GHZ deliverables are ready for team review and integration into feature/ghz.

Remaining work: PR review, shared cross-state CSV assembly and final submission.
## 12 December 2026 — Progress log setup

- Renamed this file to `Bereke's Update.md` to match the requested name and retained the prior GHZ reconciliation notes.
- Adopted this file as Bereke's per-request progress log on `feature/bereke-ghz`. Future completed requests will add a concise entry and be committed and pushed on that branch.
- This step changed documentation only; no QPU jobs, simulations, or shared team files were changed.

## 12 December 2026 — GHZ integration PR

- Created [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) from `feature/bereke-ghz` into `feature/ghz` using the prepared integration description. The GHZ reconciliation commit `930deac` is included.
- Refreshed the read-only base reference to `6388f2c`. Reviewed all 360 PR paths through GitHub's paginated file API: no unrelated paths. GitHub reports the PR as `MERGEABLE` / `CLEAN`.
- Preserved existing local edits. No merge, rebase, QPU job, or experimental-record change was made.

## 12 December 2026 — GHZ-14 Garnet confirmation audit

- Fetched `origin/feature/ghz` at `83529ee` and read Bekzhan's existing GHZ-14 pilot and nine follow-up archives without copying or modifying raw data.
- Recomputed ten complete `k=14` modular runs: 20 unique job IDs, 81,920 shots, mean score `0.5687620468843017`, sample SD `0.011780408900433657`, standardized margin `5.836983033905589`, pooled direct 95% lower `0.5623479898945342`; all ten runs certify. Nine-follow-up-only values are retained in the derived validation JSON.
- Checked fixed layout, direct wiring, 13 CZ gates, depth 11/12, common preparation and circuit hashes, and matching manifest calibration. Per-job result calibration and submitted QPY are absent from this archive; this limitation is documented.
- Updated the GHZ-only Part 2 CSV, offline submission notebook, proof, README, reconciliation report and prepared PR #5 description. The notebook executed six code cells without errors; focused archive/CSV/syntax checks passed.
- No QPU jobs, optimizer changes, raw-data edits, merge or rebase.

## 2026-12-13 · LAGRANGE GHZ-5 tomography
- Prepared a 243-setting offline cross-check from the verified native star prefix. Documented the root phase frame, fresh-count requirement, reconstruction, uncertainty and resource estimates in `results/processed/ghz/GHZ5_TOMOGRAPHY.md`.
- Both focused tests and all three notebook code cells passed. Ideal, white-noise and separable results are synthetic. No QPU use or changes to certified records.

## 2026-12-13 · LAGRANGE live tomography preflight
- Authenticated read-only. Validated one local 243-circuit IQM definition against the archived star preparation and wiring. Frozen manifest and calibration guards in ghz5_lagrange_tomography_manifest.json and src/ghz5_live_preflight.py. Rebuild with prepare(backend) and check_default(backend) at each poll. Compare only a complete matched return via compare(counts, returned_calibration).
- Provider policy limits concurrent shots to 2.5 million. No 20-circuit cap found. Plan 248,832 shots, about 102–105 execution seconds. Hold for Cluster-5, queue and budget. No jobs submitted.

## 2026-12-13 · LAGRANGE 512-shot readiness
- Verified ten collected Cluster-5 jobs and complete returned counts in Bekzhan’s 5bb38a5. Last collection 00:21:31 Rome time. Provider status operational and live calibration unchanged.
- Prepared a separate 512-shot manifest and switched the preflight and analysis to 512. All 243 fingerprints match the original. One planned job, 124,416 shots, estimated 51–53 execution seconds, direct one-sided 95% penalty 0.030236152814101167.
- Hold for dashboard verification of project balance and concurrent shots. Project views returned HTTP 401 and the SDK did not provide an active project job list. No submission.

## 13 December 2026 · Final completion
- Used the existing final worktree at 866a4ba. Verified both combined offline notebooks against the six archived series and the organizer headers. Reviewed all 66 Emerald generator diagnostics and checked four ideal Garnet basis targets. Follow-up protocols remain offline.
- Submitted exactly one authorized GHZ-5 tomography batch after live fingerprint and calibration checks. Job 01a26cef-eba6-713c-8082-cf9ce6353cbe is recorded for collection only. No retry.
- Collected 243/243 settings and 124,416 shots from the one job. Execution 49.965088 s. Linear fidelity 0.79938422, lower 0.76914807, projected 0.77797467, matched witness 0.681640625. Documented the historical shortcut and conservative bound separately.
- PR #10 landed during collection. Both independent CSV headers and all six numerical rows agree with its canonical tables, and all 66 generator failure rates match. Preserve the canonical team tables for the form.

## 13 December 2026 · GHZ-5 tomography confirmation
- Ten fresh jobs under the frozen 243 × 512 protocol, 1,244,160 shots and 501.096930 execution seconds. Verified all payloads and excluded the earlier pilot.
- Linear mean 0.794297508, SD 0.005146978, standardized margin 57.178705, pooled lower 0.784735997, 10/10 individual certifications.
- Added the canonical Part 1 tomography entry, reproducible notebook, matched witness comparison, plots and raw archives. No further submission authorized.

## 13 December 2026 · LAGRANGE error study
- Verified live-calibrated pulse timing and completed ten randomized blocks, 194,560 shots and 77.721118 QPU seconds. Preserved all job IDs and counts. No tomography or Garnet execution.
- Recorded the conditional assignment matrix and paired time and driven contrasts. SPAM is the strongest lead, with no dominant mechanism established. Updated the Part 1 optimization notes without changing any certification score.

## 13 December 2026 · Mermin
- Reproduced the retrospective analysis separately and froze the dedicated protocol at 79f917b. Ten new jobs returned 81,920 shots in 33.508089 s. Mean 12.10625, pooled lower 11.96942.
- Added the canonical row, notebook, plots, proof and marginal checks. Six QB5 flags after Holm correction limit local-model inference. No Garnet execution.

### Emerald Cluster-21 replacement preflight

Based on merged PR #17 (56b6930). Independently reproduced replacement run 01, isolated the original series and added explicit replacement selection and duplicate guards. The mocked continuation covered nine dispatches and blocked a repeat. All 24 focused tests passed. No hardware submissions or confirmation row. See [audit and pending checks](../research/CLUSTER_PACKING.md#emerald-21-replacement-confirmation-partial).

### Emerald account and status checks

Added a read-only [VS Code notebook](../../emerald_cluster21.ipynb) for hidden authentication, status-only queries for original 06 and replacement 01, and the replacement preflight. Validated notebook structure and mocked both status queries. The dashboard limits provided by the operator cover 2 circuits × 4,096 shots per job and 73,728 remaining shots. The rate is 0.75 credits per billed second. Balance, billable duration and pending work require account verification. No authority to submit is implied by connecting.

### Cluster-21 fresh calibration

Verified live Emerald calibration c4624b70, connectivity, both native hashes and wiring twice. Archived an independent zero-run [v2 protocol](../research/CLUSTER_PACKING.md#fresh-emerald-cluster-21-confirmation-on-c4624b70). All 17 focused tests passed. No jobs submitted. Balance, duplicate checks and authorization remain open.

### Cluster-21 v2 execution readiness

Added the frozen-payload runner with sequential dispatch, durable intent and ID records, collection-only recovery, calibration checks and a proposed 80-credit projection safeguard. SDK serialization and mocked failure paths passed within 23 focused tests. No live preflight repeat or submission. Dashboard duplicate clearance and explicit spending approval remain outstanding. See [recovery instructions](../research/CLUSTER_PACKING.md#v2-dispatch-and-recovery).

### Cluster-21 confirmed on Emerald

Completed exactly ten new jobs on c4624b70, with 81,920 shots and no retries. Independently counted both scores from all raw histograms. Half-credit passed the pooled test (0.512957 lower bound), two-color did not. Added only the primary score to the canonical Part 2 table. Re-executed the offline notebook with its figure and CSV check. All 19 focused runner, protocol and submission tests passed. The execution timeline totals 34.010195 seconds. See the [confirmation report](../../submission/PART_2_RESONANCE.md).

### Matched Emerald Cluster-22 pilot

Froze the control and both QB16 extensions on c4624b70 with native payloads, calibration metrics, wiring checks and the [screening rule](../research/CLUSTER_PACKING.md#matched-cluster-22-screening-on-emerald-c4624b70). Two offline tests passed. One six-circuit pilot authorized. No confirmation jobs authorized.

### Cluster-22 pilot outcome

One authorized Emerald job returned all six histograms. QB8 passed screening at 0.520386, lower limit 0.493342. QB15 failed screening. No certification claim or CSV change. Prepared ten unsubmitted QB8 definitions excluding the pilot. Three focused tests passed. [Recorded outcomes](../research/CLUSTER_PACKING.md#matched-cluster-22-screening-on-emerald-c4624b70).

### Fresh Cluster-22 QB8 series complete

All ten fresh Emerald jobs returned 81,920 shots under the pinned calibration. The pilot was excluded. Half-credit mean 0.505334, lower bound 0.496782. Certification failed, so Cluster-21 remains the largest official result. All 18 focused tests passed, including independent recounts and submission checks. [Full outcome and billing caveat](../research/CLUSTER_PACKING.md#fresh-qb8-confirmation-outcome).

### Cluster-22 reconciliation after PR #19

PR #19 merged through da084ff. Prepared a separate integration PR carrying 130136a. Verified the ten tracked intent, job, raw and usage records against summary.json. The certified Cluster-21 archive and submission/PART_2.csv match the integrated branch byte for byte.

### Garnet GHZ-10 orthogonal family

Confirmed all four targets on ten matched eight-circuit jobs after an excluded pilot. All four simultaneous lower bounds exceeded 0.5. The ideal Gram matrix is identity. Noisy-state overlaps were not measured. Preserved all 90,112 shots including the screen. The timelines sum to 29.543370 seconds (estimated 14.77 credits). Independent parity and population recounts, 11 focused tests and offline notebook reproduction passed. [Scientific report](../../submission/PART_2_RESONANCE.md#four-ghz-targets-on-the-same-ten-garnet-qubits).

### Final public submission consistency check

PR #23 merged at 4c37b2d. Updated submission-facing documentation for Cluster-21, the inconclusive ten-run QB8 series and the four certified GHZ-10 targets. Confirmed 136 linked paths, anonymous access to the public branch and form-facing files, and byte identity of both official CSVs. No hardware activity.
