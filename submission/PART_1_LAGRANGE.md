# Part 1 — LAGRANGE Spark (30%)

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

## Required task

Prepare at least two qualitatively distinct states entangled on all five qubits, certify genuine five-partite entanglement for each, and optimize preparation for the star topology. Provide a notebook link and an Excel/CSV table with the organizer's fields.

| State | Method | Mean | Threshold | Sample SD | Margin | Raw / processed | Optimization |
|---|---|---:|---:|---:|---:|---|---|
| GHZ-5 | Two-setting stabilizer witness | 0.72861328125 | 0.5 | 0.01203503 | 18.99566 | Raw | Central QB3 star, four native CZ gates |
| Cluster-5 | Two-color stabilizer witness | 0.58359375 | 0.5 | 0.01707790 | 4.89485 | Raw | Routed star, six native CZ gates, logical readout remapping |

Both have ten distinct collected jobs (pilot plus nine follow-ups per state). GHZ uses 20,480 shots; Cluster uses 40,960. Pooled one-sided 95% lower bounds are 0.701771 and 0.571499. GHZ and linear cluster are distinct state families; the cluster has a different bipartite Schmidt rank across an appropriate cut.

**Evidence:** [Part 1 draft CSV](../results/processed/lagrange/part1_draft.csv) · [Cluster-5 per-run CSV](../results/processed/lagrange/cluster5_runs.csv) · [Offline cluster audit](../src/cluster5_audit.py) · [Cluster regression tests](../tests/test_cluster5_audit.py) · [GHZ certification](../docs/research/GHZ_CERTIFICATION.md) · [GHZ reproduction notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb).

## Scoring roadmap

| Level | Requirement | Evidence status |
|---|---|---|
| 3 | Two distinct types certified; error bars and raw results | Recorded; review pilot inclusion and provenance |
| 4 | Level 3 plus a difficult third state OR a tomography cross-check, reported as a table entry | Single tomography cross-check below, eligibility for organizer review |
| 5 | Level 4 plus device-independent proof OR experimentally identify the main error source and report per entry under optimizations | Not completed |

The [tomography protocol](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ5_TOMOGRAPHY.md) and [512-shot execution manifest](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) retain 243 settings and 124,416 shots, in one completed job. Its one-sided confidence penalty is 0.03023615. The operator confirmed the default project, budget and personal job history and accepted the unavailable project-wide duplicate check. The general ten-run reporting rule warrants clarification for a tomography table entry; do not assume one job guarantees Level 4.

Pilot selection and missing hardware provenance are described in [Limitations](LIMITATIONS.md). Final grading belongs to the organizers.


## Single acquisition · separate from both confirmation rows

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

### Estimator clarification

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
