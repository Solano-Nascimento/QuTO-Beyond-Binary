# QuTO Beyond Binary | Team progress

**13 December 2026** · Integration branch **feature/ghz** · [Challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Technical handoff](TEAM_HANDOFF.md) · [Cluster evidence](README_CLUSTER.md)

Update this page in each PR. Check a box only when the named deliverable exists. Add a link, backend, run count and date for new evidence. Distinguish pilots, simulations, processed estimates and raw confirmation series. Replace the next action when it changes.

## Submission readiness

| Deliverable | Evidence today | Next decision |
|---|---|---|
| Part 1 · LAGRANGE (30%) | GHZ-5, ten jobs including one pilot | **Blocking:** prepare and certify a distinct five-qubit cluster on the star |
| Part 2 · Resonance (70%) | Garnet GHZ-14 reported and Emerald Cluster-20 confirmed, ten repetitions each | Reconcile GHZ evidence and retain both baselines while testing improvements offline |
| Shared execution | Hardware runner and mock records available | Bekzhan coordinates new jobs. Agree on budget, protocol, job IDs and stop conditions before submitting |
| Submission | Results are distributed across branches | Consolidate executable notebooks, raw and processed tables, plots, form and slides |

## Bereke · GHZ and proof

- [x] Implement two-setting GHZ certification and compare star, tree and chain layouts. [GHZ notes](README_GHZ.md)
- [x] Complete [LAGRANGE GHZ-5](STAGE_0.md), mean 0.72861 across ten jobs. The pilot has no native hash. Document any selection effect.
- [x] Report Garnet GHZ-10 mean 0.5977 over ten runs and GHZ-13 modular mean 0.6013, SD 0.0100 and margin 10.12 over ten runs. [Team report](TEAM_HANDOFF.md) · [GHZ-13 archive on Bereke's branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/1b9506b/results/processed/ghz/ghz13_garnet_modular_10runs_summary.json)
- [x] Record Emerald GHZ-20 pilot, score 0.37692 and lower limit 0.35663. Inconclusive. [Pilot and Garnet GHZ-15 preflight](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/1b9506b/results/processed/ghz/ghz20_emerald_and_ghz15_garnet_handoff.md)
- [x] Record Bekzhan's Garnet GHZ-14 series and [Bereke's audit](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/440ac59/Bereke%27s%20Update.md). One pilot plus nine repetitions, 20 job IDs and 81,920 shots. Reported mean 0.56876, sample SD 0.01178, margin 5.84 and pooled lower limit 0.56235. The GHZ-15 pilot remains inconclusive (0.50985, lower limit 0.48957).
- [ ] Reconcile [GHZ evidence](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) before export. Note missing per-job calibration responses and submitted circuit files for GHZ-14.
- [ ] Finalize the GHZ proof, limitations and submission notebook.

## Solano · Cluster states and readout research

- [x] Audit the ten GHZ-5 jobs and implement the modular GHZ estimator. [Audit](STAGE_0.md) · [Derivation and validation](STAGE_1.md)
- [x] Implement the full cluster projector, two-color witness, snapshot-based path search and parallel CZ preparation. [Tests](tests/test_cluster_two.py)
- [x] Archive Emerald pilots at 5, 10 and 15 qubits. Scores 0.90430, 0.73047 and 0.61816. One repetition per size, two jobs total. [Raw evidence](README_CLUSTER.md)
- [x] Archive the Emerald results below. Preserve Cluster-20 as the confirmed baseline.
- [x] Compare [randomized stabilizers](CLUSTER_SCALING.md) and [scheduling and redundant readout](CLUSTER_TRADEOFF.md) offline. The simulated benefit of redundancy depends on gate duration.
- [ ] **First priority** — freeze a routed Cluster-5 preparation on the LAGRANGE star. Verify the same native preparation before XZXZX and ZXZXZ rotations and check classical wiring. No LAGRANGE Cluster-5 hardware evidence is archived yet.
- [ ] After authorization, run one pilot. If the checks pass, freeze the protocol and collect ten fresh independent repetitions. Retain all counts, exclude the pilot from confirmation and export the Part 1 row with mean, sample SD and margin.
- [ ] Resume Emerald scaling offline. Compare asymmetric readout correction on held-out patterns and grouped stabilizers at equal total shots including calibration. Propagate calibration uncertainty and compare against raw scores. Validate routing and timing before considering ancillas.

### Emerald cluster evidence reviewed on 13 December

Each repetition used one job with two settings, 4,096 shots per setting, depth five and no SWAPs. Scores estimate a fidelity lower bound. Certification requires a lower confidence limit above 0.5 under the stated measurement and sampling assumptions.

| Qubits | Archive | Repetitions | Mean score | One-sided 95% lower limit |
|---|---|---:|---:|---:|
| 17 | [Pilot](results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) | 1 | 0.61035 | 0.58331 |
| 20 | [Pilot](results/raw/cluster_batches/526acd86de6542ccb531951541e0c2c1) | 1 | 0.55273 | 0.52569 |
| 20 | [Confirmation](results/raw/cluster_confirmation/emerald20_v1/summary.json) | 10 | 0.54641 | 0.53786 pooled |
| 22 | [Pilot](results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) | 1 | 0.47217 | 0.44512 |
| 24 | [Pilot](results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a) | 1 | 0.43701 | 0.40997 |

Cluster-20 used 81,920 fresh shots without mitigation or postselection. Sample SD was 0.01397 and margin was 3.32. Nine individual limits exceeded 0.5. Run 02 stayed in the analysis. The 22 and 24 pilots are inconclusive and do not establish a size ceiling.

## Bekzhan · Hardware, optimization and reporting

- [x] Set up connectivity, benchmark Garnet edges and compare naive versus optimized preparation through 20 qubits. Z endpoint population alone is a preparation diagnostic.
- [x] Implement [runner v2](src/hardware/runner_v2.py), [statistics](src/hardware/stats.py) and [Garnet preflight](results/processed/preflight_garnet.csv). Offline GHZ-20 uses 19 CZ gates without extra routing CZs.
- [x] Estimate GHZ-20 mitigation feasibility offline. The projected score near 0.564 assumes a simplified readout model. It is not a measured confirmation.
- [ ] **In progress:** verify provider limits and cost per batch. Verify the common prefix within each state and layout, then check wiring and returned shot counts. Stop on mismatch. The current runner warns on different preparation hashes.
- [ ] Confirm the authorized LAGRANGE operator and availability with Bereke. Dry-run Solano's routed cluster before scheduling ten independent jobs.
- [ ] Coordinate readout references and held-out patterns with Solano. Check existing job IDs before any retry. Keep failed attempts and original counts.
- [ ] Label population-only plots explicitly. Assemble final tables with sample SD, margins, provenance and separate processed rows. Check form and slides with the team.

## Suggested coordination for the next session

- **Bereke** — document how the GHZ-5 pilot entered the series. Cross-check Solano's witness signs, bit order and Part 1 CSV against the GHZ submission.
- **Bekzhan** — compare star layouts, confirm the operator and budget, and stop on a preparation or wiring mismatch. Save submitted circuits in QPY, returned calibration IDs, job IDs and raw counts. Check for pending jobs before retries.
- **Solano** — deliver the routed pair and an ideal regression test first. Review the pilot with the operator before authorizing a series. Keep Emerald experiments separate from Part 1.

## Next review

The immediate submission gap is LAGRANGE cluster certification. The immediate research question is whether readout or witness looseness dominates at larger sizes. Compare like-for-like layouts, shots, calibration and execution cost. A pilot is one observation per size even when multiple settings share a job. Keep credentials and local working notes out of Git.
