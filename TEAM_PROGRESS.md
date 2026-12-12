# QuTO Beyond Binary | Team progress

**12 December 2026** · Integration branch **feature/ghz** · [Challenge](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement) · [Technical handoff](TEAM_HANDOFF.md) · [Cluster evidence](README_CLUSTER.md)

Update this page in each PR. Check a box only when the named deliverable exists. Add a link, backend, run count and date for new evidence. Distinguish pilots, simulations, processed estimates and raw confirmation series. Replace the next action when it changes.

## Submission readiness

| Deliverable | Evidence today | Next decision |
|---|---|---|
| Part 1 · LAGRANGE (30%) | GHZ-5, ten jobs including one pilot | **Blocking:** prepare and certify a distinct five-qubit cluster on the star |
| Part 2 · Resonance (70%) | GHZ-13 confirmation reported on Garnet. Emerald cluster pilots up to 15 | Confirm the strongest reproducible cluster size, verify GHZ archive, agree on scoring split |
| Shared execution | Hardware runner and mock records available | Bekzhan coordinates new jobs. Agree on budget, protocol, job IDs and stop conditions before submitting |
| Submission | Results are distributed across branches | Consolidate executable notebooks, raw and processed tables, plots, form and slides |

## Bereke · GHZ and proof

- [x] Implement two-setting GHZ certification and compare star, tree and chain layouts. [GHZ notes](README_GHZ.md)
- [x] Complete [LAGRANGE GHZ-5](STAGE_0.md), mean 0.72861 across ten jobs. The pilot has no native hash. Document any selection effect.
- [x] Report Garnet GHZ-10 mean 0.5977 over ten runs and GHZ-13 modular mean 0.6013, SD 0.0100 and margin 10.12 over ten runs. [Team report](TEAM_HANDOFF.md) · [GHZ-13 archive on Bereke's branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/1b9506b/results/processed/ghz/ghz13_garnet_modular_10runs_summary.json)
- [x] Record Emerald GHZ-20 pilot, score 0.37692 and lower limit 0.35663. Inconclusive. [Pilot and Garnet GHZ-15 preflight](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/1b9506b/results/processed/ghz/ghz20_emerald_and_ghz15_garnet_handoff.md)
- [ ] **In progress:** reconcile feature/bereke-ghz evidence with feature/ghz. Verify job uniqueness and raw witness scores before export.
- [ ] Review the fixed-layout GHZ-15 Garnet preflight with Bekzhan. Prioritize a raw baseline before any new GHZ-20 mitigation claim.
- [ ] Finalize the GHZ proof, limitations and submission notebook.

## Solano · Cluster states and readout research

- [x] Audit the ten GHZ-5 jobs and implement the modular GHZ estimator. [Audit](STAGE_0.md) · [Derivation and validation](STAGE_1.md)
- [x] Implement the full cluster projector, two-color witness, snapshot-based path search and parallel CZ preparation. [Tests](tests/test_cluster_two.py)
- [x] Archive Emerald pilots at 5, 10 and 15 qubits. Scores 0.90430, 0.73047 and 0.61816. One repetition per size, two jobs total. [Raw evidence](README_CLUSTER.md)
- [ ] **In progress:** design and validate a routed LAGRANGE cluster circuit. The direct Emerald path cannot be mapped unchanged to a star. Hand off both bases and classical wiring to Bekzhan.
- [ ] Analyze ten independent LAGRANGE cluster runs and prepare a Part 1 row. Keep the data and code for both state families accessible to judges.
- [ ] Compare 17/20-qubit pilots, randomized stabilizers, readout references and selective redundancy. Predefine setting allocation, statistical limits and a fixed-budget baseline. Exploratory simulations alone do not certify new sizes.
- [ ] Select and independently confirm the final Resonance cluster protocol. Report raw results first. Keep W or Dicke optional until both required families are complete.

## Bekzhan · Hardware, optimization and reporting

- [x] Set up connectivity, benchmark Garnet edges and compare naive versus optimized preparation through 20 qubits. Z endpoint population alone is a preparation diagnostic.
- [x] Implement [runner v2](src/hardware/runner_v2.py), [statistics](src/hardware/stats.py) and [Garnet preflight](results/processed/preflight_garnet.csv). Offline GHZ-20 uses 19 CZ gates without extra routing CZs.
- [x] Estimate GHZ-20 mitigation feasibility offline. The projected score near 0.564 assumes a simplified readout model. It is not a measured confirmation.
- [ ] **In progress:** verify provider limits and cost per batch. Verify the common prefix within each state and layout, then check wiring and returned shot counts. Stop on mismatch. The current runner warns on different preparation hashes.
- [ ] Confirm the authorized LAGRANGE operator and availability with Bereke. Dry-run Solano's routed cluster before scheduling ten independent jobs.
- [ ] Coordinate readout references and held-out patterns with Solano. Check existing job IDs before any retry. Keep failed attempts and original counts.
- [ ] Label population-only plots explicitly. Assemble final tables with sample SD, margins, provenance and separate processed rows. Check form and slides with the team.

## Next review

The immediate submission gap is LAGRANGE cluster certification. The immediate research question is whether readout or witness looseness dominates at larger sizes. Compare like-for-like layouts, shots, calibration and execution cost. A pilot is one observation per size even when multiple settings share a job. Keep credentials and local working notes out of Git.
