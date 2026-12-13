# Part 1 — LAGRANGE Spark (30%)

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

## Required task

Prepare at least two qualitatively distinct states entangled on all five qubits, certify genuine five-partite entanglement for each, and optimize preparation for the star topology. Provide a notebook link and an Excel/CSV table with the organizer's fields.

| State | Method | Mean | Threshold | Sample SD | Margin | Raw / processed | Optimization |
|---|---|---:|---:|---:|---:|---|---|
| GHZ-5 | Two-setting stabilizer witness | 0.72861328125 | 0.5 | 0.01203503 | 18.99566 | Raw | Central QB3 star, four native CZ gates |
| GHZ-5 | Full Pauli tomography | 0.794297508 | 0.5 | 0.005146978 | 57.17870 | Raw | Frozen star prefix, 243 settings |
| GHZ-5 | Mermin score | 12.106250 | 8√2 | 0.142669 | 5.55509 | Raw | Shuffled settings, QB5 context flags |
| Cluster-5 | Two-color stabilizer witness | 0.58359375 | 0.5 | 0.01707790 | 4.89485 | Raw | Routed star, six native CZ gates, logical readout remapping |

The two witness rows each have ten distinct collected jobs (pilot plus nine follow-ups per state). GHZ uses 20,480 shots; Cluster uses 40,960. Pooled one-sided 95% lower bounds are 0.701771 and 0.571499. GHZ and linear cluster are distinct state families; the cluster has a different bipartite Schmidt rank across an appropriate cut.

**Evidence:** [Part 1 CSV](PART_1.csv) · [Cluster-5 per-run CSV](../results/processed/lagrange/cluster5_runs.csv) · [Offline cluster audit](../src/cluster5_audit.py) · [Cluster regression tests](../tests/test_cluster5_audit.py) · [GHZ certification](../docs/research/GHZ_CERTIFICATION.md) · [GHZ reproduction notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb).

## Dedicated Mermin entry

The [five-party Mermin analysis](MERMIN.md) uses ten fresh jobs, separate
from both tomography and the historical witness. Its pooled lower limit of
11.969417 exceeds 8√2 numerically. Six Holm-adjusted context comparisons
flag the QB5 X marginal. The local-measurement premise is therefore in doubt.
This is a conditional bound comparison, not an unrestricted DI claim.
The standardized margin uses 8√2. Do not compare M₅ directly to fidelity.

## Separate optimization evidence

The [GHZ-5 error study](LAGRANGE_ERRORS.md) measured asymmetric SPAM,
especially on QB4. Both 120 ns paired contrasts include zero at the
adjusted confidence level. The SPAM model accounts for 80.7% of the
baseline witness deficit under a transfer assumption. No correction
was applied. These blocks are outside every confirmation statistic.

## Scoring roadmap

| Level | Requirement | Evidence status |
|---|---|---|
| 3 | Two distinct types certified; error bars and raw results | Recorded; review pilot inclusion and provenance |
| 4 | Level 3 plus a difficult third state OR a tomography cross-check, reported as a table entry | Ten fresh tomography runs reported separately in the CSV. Grading remains with the organizers. |
| 5 | Level 4 plus device-independent proof OR experimentally identify the main error source and report per entry under optimizations | [Mermin entry](MERMIN.md) exceeds 8√2 with context flags. [Error study](LAGRANGE_ERRORS.md) inconclusive on causation. Organizer review required. |

## GHZ-5 tomography confirmation

Ten distinct jobs each acquired the same [frozen batch](../results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json)
of 243 settings × 512 shots. The four-CZ preparation, physical layout
(QB3, QB1, QB2, QB4, QB5), order, wiring and submitted and returned circuit
hashes matched across all jobs. Calibration `78ca3e2f-e0df-4052-97f9-9072f9c10c58` remained fixed.
No shots or runs were discarded, and no readout mitigation was applied.
The provider timelines give 501.096930 execution seconds for
1,244,160 new shots. This cross-check adds a method for GHZ-5, not a third state family.

| Quantity | Ten fresh repetitions |
|---|---:|
| Linear fidelity, mean | 0.794297508 |
| Sample SD across jobs, ddof=1 | 0.005146978 |
| Margin (mean − 0.5) / SD | 57.178705 |
| Pooled one-sided 95% lower | 0.784735997 |
| Individually certified | 10/10 |
| Mean of projected fidelities | 0.772837180 |
| Matched witness mean | 0.740039062 |
| Mean paired difference, linear minus witness | 0.054258445 |
| Paired difference sample SD | 0.023910612 |

Each comparison uses the same job’s ZZZZZ and XXXXX data, with the original
two-setting union-bound confidence rule. The paired mean has an approximate
two-sided 95% Student interval [0.037154, 0.071363]
using nine degrees of freedom. This assumes independent, approximately normal
job differences. The witness is a lower bound, so the gap does not demonstrate
improved preparation. Projection can introduce bias and is descriptive only.

Linear reconstruction commutes with equal-shot pooling. Under the range
argument below the individual penalty is 0.0302361528. For the pooled mean
it is 0.0095615111, dividing by √10. This shot-noise bound applies
to the average under independent sampling and trusted common preparation
across settings. It cannot exclude calibration drift, systematic errors or
time correlations. Individual 95% limits have no simultaneous guarantee.
The pooled projected matrix differs in general from averaging projected matrices.

[Offline notebook](../notebooks/ghz5_tomography_confirmation.ipynb) ·
[Raw records](../results/raw/ghz/ghz5_tomography_confirmation) ·
[Per-job CSV](../results/processed/ghz/ghz5_tomography_confirmation/runs.csv) ·
[Summary](../results/processed/ghz/ghz5_tomography_confirmation/summary.json)

![Paired fidelities](../results/processed/ghz/ghz5_tomography_confirmation/fidelity.png)
![Pooled matrices](../results/processed/ghz/ghz5_tomography_confirmation/density.png)

Pilot selection and missing hardware provenance are described in [Limitations](LIMITATIONS.md). Final grading belongs to the organizers.


## Exploratory pilot · excluded from the ten fresh runs

| Measurement | Estimate | One-sided 95% lower | Runs | Sample SD | Margin |
|---|---:|---:|---:|---|---|
| GHZ-5 linear tomography | 0.79938422 | 0.76914807 | 1 | N/A | N/A |
| Matched two-setting witness | 0.68164063 | 0.56160028 | same job | N/A | N/A |

All 243 returned settings matched the frozen fingerprints and calibration.
Execution took 49.965088 s from provider timestamps. The linear matrix has
minimum eigenvalue −0.05140. Projection to a positive trace-one matrix gives
0.77797467. The fixed linear bound exceeds 0.5. The 0.117744 gap to the
matched witness is descriptive because the estimators share measurements.
The original ten-run witness (0.72861328) came from a separate acquisition.
No archived shots were spliced into this reconstruction.

[Job and histograms](../results/raw/ghz/ghz5_lagrange_tomography_512) ·
[Report and matrices](../results/processed/ghz/tomography_512/report.md) ·
[Independent offline verification](part1.ipynb) · [Further protocols](FOLLOW_UP.md)

### Estimator clarification and range proof

The archived protocol's 17-setting shortcut uses only ZZZZZ for endpoint
population (0.802734375). With real coherence 0.3822021484375 it yields
0.7835693359375, lower 0.75333318. This is a sensitivity check. The
frozen reconstruction instead averages each Z correlator over every
compatible setting. The two estimators agree in expectation under the
common-state model, not necessarily on finite data. Matched X even
parity is 0.87890625. No estimator was selected by its observed score.

The fixed penalty is conservative for the implemented average. In the
GHZ projector each nonidentity even Z string has coefficient 1/32.
For a setting s its weighted diagonal contribution has range at most
r_s = Σ 1/(16 × 3^(5−w)), summing over compatible even strings of
weight w = 2 or 4. Thus Σ r_s = 15/16 and max r_s ≤ (10/27 + 5/3)/16.
The sum of squared ranges is at most their product, below 1/4. The
16 disjoint X/Y parity settings contribute 16/16² = 1/16. With independent
shots and trusted measurements the frozen one-sided Hoeffding penalty
sqrt(log(20) × (1/4 + 1/16)/(2 × 512)) remains valid. It does not cover
setting-dependent preparation, drift or systematic measurement bias.
