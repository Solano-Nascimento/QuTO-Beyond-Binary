# Limitations and reporting integrity

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

## Statistical and physical assumptions

All reported raw series retain every shot, with no mitigation or post-selection. Fidelity witnesses assume trusted measurements, common preparation across settings and the stated shot-level sampling conditions. Readout errors, rotation errors, drift and correlations can bias inference; compilation fingerprints alone do not eliminate these effects. Pooled lower bounds concern the average prepared state under the declared assumptions. The bounds are one-sided 95% statements, not simultaneous coverage over every run and explored configuration.

## Mermin locality caveat

The [Mermin row](MERMIN.md) uses ten fresh jobs. The earlier tomography
extraction is retrospective only. Six of 600 prospective comparisons of
unchanged-subset correlators across settings flag QB5 after Holm adjustment.
Neither randomized order nor matched circuit hashes exclude context-dependent
readout, crosstalk or drift. A shared processor does not close locality or
measurement-independence loopholes. The theoretical threshold comparison is
conditional. The earlier fidelity witnesses also rely on trusted settings.

## Pilot inclusion

**Multiple comparisons.** We explored several sizes, layouts and witnesses. We excluded the selection pilots from the fresh Cluster-14, Cluster-15 and Cluster-16 series on Garnet and the fresh Cluster-21 and Cluster-22 series on Emerald. Their pointwise limits do not assign 95% confidence to the largest result selected across all experiments. The eight [Cluster-12 targets](../docs/research/CLUSTER_FLEXIBILITY.md) use a separate simultaneous 95% Bonferroni bound and exclude their pilot.

LAGRANGE GHZ-5 and Cluster-5, and GHZ confirmation workflows where applicable, include a pilot in the reported ten-run set. Protocol matching is not a substitute for documenting the decision to continue. GHZ-5's pilot-selection policy was not recorded prospectively; nine follow-ups alone average 0.72840712. Cluster-5's nine follow-ups alone average approximately 0.58523. The nine-run sensitivity results do not meet the ten-run reporting requirement. Review selection effects and disclose the actual policy before submission.

## Provenance

- GHZ-5: original pilot hash absent in its raw sidecar; later read-only payload retrieval supports matching submitted circuits. [Hash audit](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/lagrange_pilot_hash_audit/FINDINGS.md).
- GHZ-14: archive manifests/dry run match preparation, wiring and circuit fingerprints. Per-job returned calibration and submitted QPY are absent. [Validation record](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/ghz14_garnet_modular_validation.json).
- Cluster-5: ten unique job records and matching manifest settings are archived, but the manifests cannot establish calibration stability or independently reconstruct submitted native circuits. [Cluster-5 audit notes](../docs/team/TEAM_PROGRESS.md).
- Cluster-20: one of ten individual lower bounds is below 0.5; its counts were retained. [Confirmation summary](../results/raw/cluster_confirmation/emerald20_v1/summary.json).

## Incomplete experiments

| Pilot | Score | Lower 95% | Interpretation |
|---|---:|---:|---|
| GHZ-15 Garnet | 0.50985 | 0.48957 | Inconclusive |
| GHZ-20 Emerald | 0.37692 | 0.35663 | Inconclusive |
| Cluster-22 Emerald | 0.47217 | 0.44512 | Inconclusive |
| Cluster-24 Emerald | 0.43701 | 0.40997 | Inconclusive |
| Cluster-22 witness, 13 Dec Emerald | 0.47046 | 0.44341 | Inconclusive |
| Cluster-22 references + witness, 13 Dec Emerald | 0.42139 | 0.39434 | Inconclusive |

Simulated mitigation feasibility is not a measured improvement. GHZ-5 tomography has ten fresh runs. [Matched controls](LAGRANGE_ERRORS.md) cannot separate preparation from readout. No device-independent result, experimentally established dominant error source or confirmed orthogonal-state hardware series is claimed here. Neither a failed pilot nor a theoretical witness proves a maximum attainable hardware size.

Review [GHZ reconciliation](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/results/processed/ghz/RECONCILIATION_REPORT.md) before final export.
