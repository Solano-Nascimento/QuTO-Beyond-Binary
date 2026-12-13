# Submission guide

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

[Organizer challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Team challenge brief](../docs/HACKATHON_BRIEF.md) · [Official Google Form](https://docs.google.com/forms/d/e/1FAIpQLScv-GBCsWWsjfMqS17qo2vZuNP8gHMln1oqiMin1acDNKOKMw/viewform?usp=sharing&ouid=116245164692680856692)

[Tomography confirmation](PART_1_LAGRANGE.md) uses ten fresh acquisitions. The exploratory pilot is excluded.

The two evaluator links are [Part 1 · LAGRANGE](../notebooks/part1_lagrange.ipynb) and [Part 2 · Resonance](../notebooks/part2_resonance.ipynb). The latter includes all 21 rows across 120 distinct jobs, including the independent 22-site randomized confirmation. If the form also requires tables, [PART_1.csv](PART_1.csv) covers five rows and the [expanded Part 2 draft](final_review/PART_2_candidate.csv) covers 21. Check the notebook links before uploading. The [compact Part 2 check](part2.ipynb) and PART_2.csv cover only the earlier ten rows. Lowercase CSVs are historical.

| Deliverable | Status / next action |
|---|---|
| Part 1 — GHZ-5 and Cluster-5 | [Combined CSV](PART_1.csv) |
| Level 5 Mermin entry | [Dedicated test](MERMIN.md) · [Notebook](../notebooks/ghz5_mermin.ipynb) · QB5 context flags limit interpretation |
| Paired timing | [QB5 localization](QB5_LOCALIZATION.md) · [Optimization](QB5_OPTIMIZATION.md) · Residual contrast remains |
| Level 5 investigation | [Measured controls](LAGRANGE_ERRORS.md) · [Notebook](../notebooks/lagrange_error_study.ipynb) · Dominant cause unresolved |
| Part 1 notebook | [Reproduce all five Part 1 rows](../notebooks/part1_lagrange.ipynb) |
| Level 4 tomography cross-check | [Ten-job analysis](../notebooks/ghz5_tomography_confirmation.ipynb) · [Per-job values](../results/processed/ghz/ghz5_tomography_confirmation/runs.csv) |
| Part 2 raw scaling results | Recorded; [Part 2](PART_2_RESONANCE.md) |
| Combined Part 2 results | [CSV](PART_2.csv) · [Offline notebook](../notebooks/part2_resonance.ipynb) |
| Criterion 1 | [Theory](THEORETICAL_CORRECTNESS.md) |
| Criterion 2 | [Optimization](HARDWARE_OPTIMIZATION.md) |
| Criteria 3 and 4 | Team decision pending; suggested 30% qubit count / 10% flexibility within Part 2 |
| Bonus explanations | [Scalability](SCALABILITY.md) |
| Integration and final form | [Review answers](FORM_ANSWERS.md), confirm weights and submit |

## Reporting rules

Keep every shot. Always report raw results. Readout-error mitigation may be an additional processed row, not a replacement. For reported experimental rows, use the mean and standard deviation of at least ten independent runs of the same circuit in separate jobs. Preserve the threshold, signed margin on the entangled side and relevant notebook/optimization links. A one-off pilot or a simulated estimate is not a completed ten-run hardware series.

The two notebooks check all CSV fields. Regenerate the tables and rerun both notebooks after any change to the reported series.
