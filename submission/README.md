# Submission guide

> **Submission preparation snapshot — 13 December 2026.** Review draft, not a submitted Google Form. Integration baseline: `dc49915`. GHZ evidence awaiting [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) is linked to immutable commit `ccc6d5c`. Original files remain unchanged.

[Organizer challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Team challenge brief](../docs/HACKATHON_BRIEF.md) · [Official Google Form](https://docs.google.com/forms/d/e/1FAIpQLScv-GBCsWWsjfMqS17qo2vZuNP8gHMln1oqiMin1acDNKOKMw/viewform?usp=sharing&ouid=116245164692680856692)

| Deliverable | Status / next action |
|---|---|
| Part 1 — two distinct five-qubit states | Recorded; [two-state CSV draft](../results/processed/lagrange/part1_draft.csv) |
| Part 1 notebook link | Unified notebook pending; see [Reproducibility](REPRODUCIBILITY.md) |
| Level 4 tomography cross-check | Prepared, not executed; [512-shot manifest](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz5_lagrange_tomography_512_manifest.json) |
| Part 2 raw scaling results | Recorded; [Part 2](PART_2_RESONANCE.md) |
| Final combined Part 2 CSV | Pending; [GHZ-only CSV](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/GHZ_PART2_SUBMISSION.csv) and [Cluster-20 summary](../results/raw/cluster_confirmation/emerald20_v1/summary.json) |
| Criterion 1 | [Theory draft](THEORETICAL_CORRECTNESS.md) |
| Criterion 2 | [Optimization draft](HARDWARE_OPTIMIZATION.md) |
| Criteria 3 and 4 | Team decision pending; suggested 30% qubit count / 10% flexibility within Part 2 |
| Bonus explanations | [Scalability](SCALABILITY.md) |
| Integration and final form | Review [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5), verify links and submit |

## Reporting rules

Keep every shot. Always report raw results. Readout-error mitigation may be an additional processed row, not a replacement. For reported experimental rows, use the mean and standard deviation of at least ten independent runs of the same circuit in separate jobs. Preserve the threshold, signed margin on the entangled side and relevant notebook/optimization links. A one-off pilot or a simulated estimate is not a completed ten-run hardware series.

This documentation-only proposal does not overwrite CSVs, submit the form, run hardware or merge a contributor's branch.
