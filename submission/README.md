# Submission guide

> **13 December 2026** · Integrated baseline `866a4ba` includes PRs #5, #8 and #9. Pending review and form submission.

[Organizer challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Team challenge brief](../docs/HACKATHON_BRIEF.md) · [Official Google Form](https://docs.google.com/forms/d/e/1FAIpQLScv-GBCsWWsjfMqS17qo2vZuNP8gHMln1oqiMin1acDNKOKMw/viewform?usp=sharing&ouid=116245164692680856692)

| Deliverable | Status / next action |
|---|---|
| Part 1 — two distinct five-qubit states | [Combined CSV](part1.csv) |
| Part 1 notebook link | [Unified notebook](part1.ipynb) · [Reproducibility](REPRODUCIBILITY.md) |
| Level 4 tomography cross-check | Submitted once, collection pending · [512-shot manifest](../results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) |
| Part 2 raw scaling results | Recorded; [Part 2](PART_2_RESONANCE.md) |
| Part 2 | [Combined CSV](part2.csv) · [Unified notebook](part2.ipynb) |
| Criterion 1 | [Theory draft](THEORETICAL_CORRECTNESS.md) |
| Criterion 2 | [Optimization draft](HARDWARE_OPTIMIZATION.md) |
| Criteria 3 and 4 | Team decision pending; suggested 30% qubit count / 10% flexibility within Part 2 |
| Bonus explanations | [Scalability](SCALABILITY.md) |
| Integration and final form | PR #5 merged. Review combined tables and submit the form |

## Reporting rules

Keep every shot. Always report raw results. Readout-error mitigation may be an additional processed row, not a replacement. For reported experimental rows, use the mean and standard deviation of at least ten independent runs of the same circuit in separate jobs. Preserve the threshold, signed margin on the entangled side and relevant notebook/optimization links. A one-off pilot or a simulated estimate is not a completed ten-run hardware series.

[Offline diagnostics and proposed protocols](FOLLOW_UP.md) are separate from confirmation tables.
