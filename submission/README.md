# Submission guide

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

[Organizer challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Team challenge brief](../docs/HACKATHON_BRIEF.md) · [Official Google Form](https://docs.google.com/forms/d/e/1FAIpQLScv-GBCsWWsjfMqS17qo2vZuNP8gHMln1oqiMin1acDNKOKMw/viewform?usp=sharing&ouid=116245164692680856692)

**Update after the checklist below** · [Tomography completed](PART_1_LAGRANGE.md) in one job. This supersedes the earlier “prepared” status. See [proposed experiments and Emerald diagnostics](FOLLOW_UP.md).

The [Part 1](part1.ipynb) and [Part 2](part2.ipynb) independent checks reproduce the same six rows. Use the team tables for the form.

| Earlier review snapshot | Status / next action |
|---|---|
| Part 1 — GHZ-5 and Cluster-5 | [Combined CSV](PART_1.csv) |
| Part 1 notebook | [Reproduce both five-qubit series](../notebooks/part1_lagrange.ipynb) |
| Level 4 tomography cross-check | Prepared, not executed; [512-shot manifest](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) |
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
