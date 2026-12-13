# Submission guide

> **13 December 2026** · Part 1 evidence includes the completed paired timing experiment. The team has yet to confirm the final links and submit the Google Form.

[Organizer challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Team challenge brief](../docs/HACKATHON_BRIEF.md) · [Official Google Form](https://docs.google.com/forms/d/e/1FAIpQLScv-GBCsWWsjfMqS17qo2vZuNP8gHMln1oqiMin1acDNKOKMw/viewform?usp=sharing&ouid=116245164692680856692)

[Tomography confirmation](PART_1_LAGRANGE.md) uses ten fresh acquisitions. The exploratory pilot is excluded.

Use the uppercase CSVs for the form. The [compact Part 2 check](part2.ipynb) and [full notebook](../notebooks/part2_resonance.ipynb) reproduce ten rows from 90 distinct jobs. Lowercase CSVs are historical.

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
| Criterion 1 | [Theory draft](THEORETICAL_CORRECTNESS.md) |
| Criterion 2 | [Optimization draft](HARDWARE_OPTIMIZATION.md) |
| Criteria 3 and 4 | Team decision pending; suggested 30% qubit count / 10% flexibility within Part 2 |
| Bonus explanations | [Scalability](SCALABILITY.md) |
| Integration and final form | [Review answers](FORM_ANSWERS.md), verify links after publishing, confirm weights and submit |

## Reporting rules

Keep every shot. Always report raw results. Readout-error mitigation may be an additional processed row, not a replacement. For reported experimental rows, use the mean and standard deviation of at least ten independent runs of the same circuit in separate jobs. Preserve the threshold, signed margin on the entangled side and relevant notebook/optimization links. A one-off pilot or a simulated estimate is not a completed ten-run hardware series.

The two notebooks check all CSV fields. Regenerate the tables and rerun both notebooks after any change to the reported series.
