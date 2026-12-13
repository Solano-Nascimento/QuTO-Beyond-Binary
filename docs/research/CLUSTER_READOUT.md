# Emerald readout study | 13 December 2026

**Decision.** Keep Cluster-20 as the raw baseline. Do not submit a corrected score or claim a larger state from the archived snapshot. The independent assignment model fails necessary checks on the same data it would correct.

## Data and reproduction

Use the repository Python environment including NumPy and SciPy. The local IQM quality snapshot must describe calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`. The loader checks the paths, settings, job IDs, calibration IDs, raw shots and archived pass probabilities from the [diagnostic study](CLUSTER_DIAGNOSTICS.md). No QPU connection or token is used.

~~~powershell
python -m src.cluster_readout calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json
python -m pytest -q tests/test_cluster_readout.py
~~~

The [scenario table](../../results/processed/cluster_diagnostics/readout_scenarios.csv) contains **conditional sensitivity calculations only**. All rows reuse the original two settings, depth five, with n−1 CZ gates. Cluster-20 pools ten fresh jobs. The 22 and 24 pilots share one job and provide no between-job SD. No runs or outcomes were removed.

| Target | Shots per basis | Raw score | Raw lower limit | Snapshot inverse estimate | Conditional inverse lower at 1 pp | Conditional forward lower at 1 pp |
|---|---:|---:|---:|---:|---:|---:|
| 20 | 40,960 | 0.54641 | 0.53786 | 0.99016 | 0.47277 | 0.53092 |
| 22 | 4,096 | 0.47217 | 0.44512 | 0.95632 | 0.33684 | 0.43441 |
| 24 | 4,096 | 0.43701 | 0.40997 | 0.96508 | 0.27664 | 0.39765 |

One percentage point (pp) means an absolute error of 0.01 in either direction of every assignment rate. No measured uncertainty radius is available. The inverse point estimate stays fixed as the allowed mismatch grows. The lower limits account for the assumed radius and sampling error separately. Each uses an individual one-sided 95% rule, without coverage for selecting among scenarios. Neither method corrects basis rotations, entangling gates or correlated assignment errors.

## Why the snapshot fails

An ideal local parity failure probability must be nonnegative for any prepared state. At the Cluster-20 check centered on QB12, the inverse estimate is −2.80%. Directly in the raw data, 868 of 40,960 shots fail (2.12%). Even taking the smaller error direction on every site, the independent snapshot model requires a population failure probability of at least 2.85%. Its binomial lower-tail probability is approximately 1.0 × 10⁻²⁰ under independent shots.

The [check table](../../results/processed/cluster_diagnostics/readout_checks.csv) tests 66 generator instances at five radii using two diagnostics. As an exploratory multiplicity screen we use 0.05 / 660 for the binomial tail and log(13,200) for the log evidence threshold. The two columns below can flag the same check. These diagnostics were developed after inspecting the archives and require prospective validation.

| Allowed drift | Inverse flags (20 / 22 / 24) | Direct flags (20 / 22 / 24) |
|---|---|---|
| 0 pp | 12 / 3 / 2 | 5 / 0 / 0 |
| 0.5 pp | 3 / 0 / 1 | 0 / 0 / 0 |
| 1 pp | 0 / 0 / 0 | 0 / 0 / 0 |

Passing these checks does not validate the model. The observed discrepancy could reflect differences between the calibration protocol and the circuits, time variation, bit mapping or correlated errors. The archive alone cannot distinguish them. The 1 pp scenario illustrates sensitivity and is not an empirically established bound.

## Methods

Assume independent classical flips conditional on the true string. Write a = P(1|0), b = P(0|1), d = 1−a−b for each site. Rates must stay below 1/2. For the inverse, assign observed bit y signed weights w₁ = (y−a)/d and w₀ = 1−w₁. Their conditional expectations recover the true bit indicators under the specified channel. Contract the product of these weights with each color's joint parity event. Carry the shared Z bit between adjacent checks and fix absent endpoints to zero. This uses linear work per string and retains negative contributions.

For the two-setting score the Hoeffding penalty is B √[log(20)(1/N₀+1/N₁)/2], where B = ∏(1+2 max(a,b)/d). Each inverse column sums to one and has absolute sum at most its local factor. Thus every joint event weight lies between (1−B)/2 and (1+B)/2. If each true rate differs by at most ε, each inverse-composed channel column differs from the identity by at most 2ε/d in absolute sum. Expanding the tensor product gives an event bias bound of (∏(1+2ε/d)−1)/2 per basis, since the signed difference sums to zero.

The forward bound uses no inversion. For a valid string, the maximum pass probability U is computed with independent flip rates max(0,min(a,b)−ε). The probability of zero syndrome is the average of parity expectations over the binary row span of the checks. Each expectation is a product of nonnegative factors (1−2p), hence decreases with each flip rate. For an invalid string at least one failed check must flip. Bound its probability by the largest local odd-flip probability T using max(a,b)+ε. With true pass probability q, observed pass probability is at most T+(U−T)q. Sum the two resulting lower estimates of q, subtract one and use Hoeffding with widths 1/(U−T). This requires U greater than T.

For the direct diagnostic, the smallest odd-flip probability on each support bounds the observed failure probability from below even for imperfect preparation. For the inverse diagnostic, let F be the local inverse failure weight, b₀ the local bias bound and M the upper weight bound. If the assignment model holds, V = (F+b₀)/(M+b₀) has nonnegative conditional mean and is at most one. For each fixed λ in {0.01, 0.025, 0.05, 0.1, 0.2, 0.4, 0.8}, the product over shots of (1−λV) has expectation at most one. Average the seven products before taking the natural log. This avoids treating individual negative estimates as automatic violations.

## Measurement definitions and historical metadata

The export contains two unheralded SSRO families plus separate heralded variants. Run `python -m src.emerald_metrics` offline to reproduce the [comparison](../../results/processed/cluster_diagnostics/ssro_families.csv). With zero assumed drift and a separate exploratory screen over 66 checks × two families × two diagnostics, the inverse flags for 20/22/24 are 12/3/3 for measure.constant and 2/3/3 for measure_fidelity.shelved_constant. The direct flags are 5/0/2 and 1/0/0. This screen uses 264 comparisons, distinct from the 660-comparison drift study above. Neither family passes all checks. Choosing the family with fewer flags after seeing the results would bias validation.

Use the [IQMClient metadata methods](https://docs.iqm.tech/iqm-client/api/iqm.iqm_client.iqm_client.IQMClient.html) before considering pulse access. In an interactive terminal with the repository environment active, run `python -m src.emerald_metrics --inspect-history`. Enter a Resonance token only at the hidden prompt. The command requests the historical dynamic architecture and quality metrics for the exact archived calibration UUID. It never submits circuits. The local summary in `calibration_data/emerald_history_local.json` is ignored by Git. It records per-qubit measurement defaults, whether the metric set ID matches and maximum assignment-rate changes. Check for access errors before interpreting partial output. A default implementation does not prove which override, heralding setting or compiled operation a past job used.

## Historical metadata verified on 13 December 2026

The read-only query returned the archived calibration ID and the same quality set ID, `2d9dbfad-ef10-4a46-977e-aed594864b91`. The maximum absolute rate difference was zero for both unheralded families across all 28 physical qubits in the three layouts. This compares two copies of the same record and does not measure temporal stability.

All 28 sites use constant as the default implementation of measure and measure_012. The separate measure_fidelity operation defaults to shelved_constant. The archived code builds ordinary measurements and passes no explicit implementation to the backend. The installed Qiskit adapter translates these to measure. Keep measure.constant as the working hypothesis pending job-level verification of overrides and heralding.

The 56 directional uncertainties for measure.constant range from 0.068 to 0.242 percentage points. For a separate direct diagnostic, replace each site's lower flip rate by max(0, min over directions of rate − k × reported uncertainty). Evaluate the binomial lower tail against the archived observed failure for each generator, with screening threshold 0.05/(66 × 4).

| Multiplier k | Cluster-20 flags | Cluster-22 flags | Cluster-24 flags | QB12 floor in Cluster-20 |
|---|---:|---:|---:|---:|
| 0 | 5 | 0 | 2 | 2.848% |
| 1 | 2 | 0 | 0 | 2.453% |
| 2 | 0 | 0 | 0 | 2.057% |
| 3 | 0 | 0 | 0 | 1.658% |

QB12 and QB50 remain flagged at k = 1. These multipliers are sensitivity scenarios, not simultaneous confidence intervals. The direct screen alone loses power as the allowed range grows. It cannot validate the inverse correction. Review original job settings before commissioning references.

## Job and pulse metadata review · 13 December 2026

The first query returned NotFoundError for all 11 job IDs. The IDs match the ten archived Cluster-20 runs and the one combined 22/24 pilot. The response alone cannot establish whether the records are inaccessible or absent. The historical calibration query succeeded with 355 selected fields. For PRX, 28 durations explicitly marked in seconds correspond to 24 ns. Of 30 CZ entries, only QB44–QB50 and QB50–QB51 specify seconds (40 ns each). Only QB50 has an ordinary measurement duration in seconds (360 ns). The remaining CZ durations lack units and 27 ordinary measurement durations carry voltage units. Exclude ambiguous values from timing estimates.

Run `python -m src.emerald_metrics --original-project` and enter a token from the project that submitted the jobs. The command only reads existing definitions. It skips pulse retrieval and saves a separate timestamped, Git-ignored report in calibration_data. Review lookup, payload and decoding failures separately. If the original account also cannot retrieve them, use the original project dashboard to check the archived IDs and request a provider export. A fresh diagnostic can test present behavior but cannot recover past settings.

### First query for reference

Run `python -m src.emerald_metrics --inspect-jobs` with access to the original project. This reads ten Cluster-20 job definitions and the single 22/24 batch, plus the historical calibration set if permitted. The ignored report `calibration_data/emerald_jobs_local.json` retains job settings, wiring checks and selected pulse metrics. Missing or unitless timing fields must not be interpreted as seconds. Job and calibration permissions may differ. No circuit is submitted.

Check for 4,096 shots per setting, no heralding, matching wiring and ordinary measurements. Compare the requested calibration with returned IDs. Submitted definitions cannot establish every server-side compilation decision.

## Proposed validation with Bekzhan

1. First verify physical bit order, calibration definitions and available reference archives. Preserve the existing raw baseline. New references cannot retroactively establish the historical rates.
2. After authorization, start with the 22-site layout. Use all-zero and all-one strings for fitting. Reserve alternating strings and repeating 0011 and 1100 strings for validation. Generate patterns in logical order and record the physical mapping. Use the same simultaneous measurement group and interleave references with fresh witness data.
3. An initial diagnostic design uses six patterns × two time blocks × 2,048 shots = 24,576 reference shots, plus 8,192 witness shots. Verify cost and provider limits first. This screens for large discrepancies and does not guarantee sub-percent precision.
4. Compare per-bit and neighboring joint errors across patterns and time. Distinguish preparation errors in reference circuits from readout. Stop on mapping changes, calibration changes or unexplained residuals. Before confirmation, freeze the method and allocate the confidence budget across calibration and witness sampling. Keep raw and processed results separate. Repeat independently on LAGRANGE.

## Offline 22-qubit reference pilot

The repository now has a dry-run implementation in `src/cluster_emerald_readout.py`. It does not open an account, submit circuits or spend credits. Run it with:

~~~powershell
.\.venv\Scripts\python.exe -m src.cluster_emerald_readout
python -m pytest -q tests/test_cluster_emerald_readout.py
~~~

The plan allocates 32,768 shots: 24,576 for six reference patterns in two 2,048-shot blocks, plus 8,192 for the even-X and odd-X witness settings. The fitting set is all-zero and all-one. Alternating `0101`/`1010` and repeating `0011`/`1100` are held out for validation. The script records the 22-site logical-to-physical layout and refuses to submit.

## Cluster-22 live result · 13 December 2026

Job `01a26d00-2b2c-7044-87ae-fca26b38ec47` completed with 4,096 even-setting shots and 4,096 odd-setting shots. Both bases returned the pinned calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`.

| Basis | Pass probability | Raw shots |
|---|---:|---:|
| Even-X | 0.730712890625 | 4,096 |
| Odd-X | 0.73974609375 | 4,096 |

The raw witness score was `0.470458984375` and the individual one-sided 95% lower limit was `0.44341494714683927`. It did not certify genuine entanglement in this run and must not be combined with Cluster-20 as a confirmation series. The result is archived under `results/raw/cluster/56de67f0abed4bce886b923366f5c3e4/`.

## Queue-optimized batched design

The first queue wait was about 36 minutes, while execution was about 5 seconds. The completed queue-optimized design used one Cluster-22 job containing six known readout patterns and the two witness bases, rather than repeating a witness-only job:

- 8 circuits total;
- 4,096 shots per circuit;
- 32,768 total shots;
- 22-qubit witness with no post-selection or readout mitigation;
- all-zero/all-one fitting patterns;
- alternating and 0011/1100 held-out patterns;
- one queue entry and one returned calibration ID.

This batch is prepared for offline review by `batched_job_plan()`. It remains submission-disabled until a live preflight, credit review and explicit approval. Do not assume the batch will improve the witness: its purpose is to distinguish preparation loss from readout inconsistency and time drift.

Run a live metadata/native preflight without submitting:

~~~powershell
.\.venv\Scripts\python.exe -m src.cluster_emerald_readout --live
~~~

After reviewing the matched layout and calibration, submit the single optimized job with:

~~~powershell
.\.venv\Scripts\python.exe -m src.cluster_emerald_readout --live --submit
~~~

The command asks for the Resonance token through a hidden prompt, then requires the exact text `SUBMIT EMERALD CLUSTER22 READOUT`. The six reference circuits and two witness circuits use 4,096 shots each and are collected in one job.

## Batched Cluster-22 live result · 13 December 2026

Job `01a26d2d-1be5-730c-8dd8-489f987e2fe6` returned eight circuits with 4,096 shots each in one Emerald batch. All circuits used calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`.

| Circuit | Match/pass probability |
|---|---:|
| 000...0 reference | 0.871582 |
| 111...1 reference | 0.713135 |
| 0101 reference | 0.728516 |
| 1010 reference | 0.830078 |
| 0011 reference | 0.819824 |
| 1100 reference | 0.694580 |
| Even-X witness | 0.711914 |
| Odd-X witness | 0.709473 |

The witness score was `0.42138671875`, and the individual one-sided 95% lower limit was `0.39434268152183927`. The batch did not certify genuine entanglement and did not improve on the previous Cluster-22 witness run (`0.470459`).

The unequal reference matches are evidence for a follow-up study, not a ready-to-use readout correction. The archived snapshot assignment model remains inconsistent with prior Cluster-20 diagnostics. Before another QPU job, we should freeze a time-drift/reference analysis and compare at least:

1. fitted two-pattern rates;
2. independent held-out pattern residuals;
3. neighbor-joint readout residuals;
4. raw witness behavior without mitigation;
5. an offline simulated candidate at equal total shots.

## Live submission handoff

No IQM token is stored in the repository or environment. Submission therefore remains disabled until an interactive Resonance session is opened.

The smallest Cluster-22 QPU experiment uses the archived 22-site layout, 21 CZ gates per witness circuit, two witness bases and 4,096 shots per basis. From the repository root:

~~~powershell
.\.venv\Scripts\python.exe -m src.cluster_pilot calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json --qubits 22 --parallel --shots 4096 --live
~~~

The live command pins the Emerald calibration, verifies the layout and native preparation, and stops without submission. Add `--submit-one` only after reviewing the provider dashboard and type the exact confirmation prompt. It will ask for the token through a hidden terminal prompt and must not be passed in chat or written to Git.

## Cluster-22 live status

Two completed Cluster-22 Emerald jobs are now archived:

- Witness-only job `01a26d00-2b2c-7044-87ae-fca26b38ec47`: score `0.470458984375`, lower limit `0.44341494714683927`.
- Eight-circuit reference/witness batch `01a26d2d-1be5-730c-8dd8-489f987e2fe6`: score `0.42138671875`, lower limit `0.39434268152183927`.

Both are inconclusive. Neither result supersedes Cluster-20. Preserve the raw directories and do not apply the archived assignment model as a correction without an independent held-out validation.

## Why the second job returned faster

The faster result was not evidence of a stable queue advantage. The first job waited roughly 36 minutes and ran in roughly 5 seconds; the second batch had shorter observed queue time and similarly short execution. Queue priority and availability are dynamic. A provider queue counter is not a timing guarantee.

The second submission did reduce operational overhead by combining six reference patterns and two witness settings into one job. It was 8 circuits and 32,768 shots, with one queue entry and one shared calibration context. Future jobs should continue batching independent measurements only after prespecifying circuit order, shot allocation, mapping and stop conditions.
