# Limitations and reporting integrity

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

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

The [paired timing experiment](QB5_OPTIMIZATION.md) compared two arms in the same ten jobs. The 2 versus 0 flags use separate Holm corrections across 2,880 tests per arm. The six earlier flags came from another acquisition and a smaller comparison family. Failure to detect any adjusted difference cannot prove locality. The prespecified residual QB5 contrast was 0.019287 (95% interval 0.004553 to 0.034021). A 60 ns timing change cannot separate control leakage, multiplexed readout, drift or other shared-device effects. Neither Mermin row establishes a loophole-free test or genuine multipartite nonlocality.

The [assignment analysis](QB5_LOCALIZATION.md) is exploratory. Conditioning and agreement on held-out computational inputs cannot establish transfer to entangled states or rotated measurements. The 80.74% model ratio is not a measured causal fraction. No validated readout mitigation is claimed, and no processed sensitivity estimate enters the official rows.

## Pilot inclusion

**Multiple comparisons.** We explored several sizes, layouts and witnesses. We excluded the selection pilots from the fresh Cluster-15 and Cluster-16 series on Garnet and the fresh Cluster-21 and Cluster-22 series on Emerald. Their pointwise limits do not assign 95% confidence to the largest result selected across all experiments. The eight [Cluster-12 targets](../docs/research/CLUSTER_FLEXIBILITY.md) use a separate simultaneous 95% Bonferroni bound and exclude their pilot.

LAGRANGE GHZ-5 and Cluster-5, and GHZ confirmation workflows where applicable, include a pilot in the reported ten-run set. Protocol matching is not a substitute for documenting the decision to continue. GHZ-5's pilot-selection policy was not recorded prospectively; nine follow-ups alone average 0.72840712. Cluster-5's nine follow-ups alone average approximately 0.58523. The nine-run sensitivity results do not meet the ten-run reporting requirement. Review selection effects and disclose the actual policy before submission.

## Provenance

- GHZ-5: original pilot hash absent in its raw sidecar; later read-only payload retrieval supports matching submitted circuits. [Hash audit](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/results/processed/ghz/lagrange_pilot_hash_audit/FINDINGS.md).
- GHZ-14: archive manifests/dry run match preparation, wiring and circuit fingerprints. Per-job returned calibration and submitted QPY are absent. [Validation record](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/results/processed/ghz/ghz14_garnet_modular_validation.json).
- Cluster-5: ten unique job records and matching manifest settings are archived, but the manifests cannot establish calibration stability or independently reconstruct submitted native circuits. [Cluster-5 audit notes](../docs/team/TEAM_PROGRESS.md).
- Cluster-20: one of ten individual lower bounds is below 0.5; its counts were retained. [Confirmation summary](../results/raw/cluster_confirmation/emerald20_v1/summary.json).

## Completed series and limits of inference

- [Emerald Cluster-21](../results/raw/cluster_confirmation/emerald21_v2_c4624b70/summary.json) passed the pooled half-credit test (0.512957). Two individual runs passed. The secondary conventional score did not certify. Earlier series were kept separate.
- [Emerald Cluster-22](../results/raw/cluster_confirmation/emerald22_qb8_c4624b70/summary.json) completed all ten fresh jobs after QB8 selection. The pooled lower limit was 0.496782 with zero individual passes. The [separate randomized test](final_review/README.md) passed a pointwise test using 960 draws. Its limit does not cover the search across protocols. Neither these data nor the negative Garnet Cluster-16 series establish a hardware ceiling.
- [Garnet Cluster-15](PART_2_RESONANCE.md#what-scales-and-where-it-stops) has complete confirmation counts. The requested calibration appears in the manifest, but independent returned calibration records and the original screening manifest are unavailable. Cluster-14 remains excluded for missing raw records.
- [Four GHZ-10 targets](PART_2_RESONANCE.md#flexibility) share ten fresh jobs. The four pooled lower limits have simultaneous 95% coverage under the stated assumptions. Fixed order can confound target and time effects. Statevectors establish ideal orthogonality only. GME certification does not imply zero overlap between noisy outputs.

## Inconclusive exploratory pilots

| Pilot | Score | Lower 95% | Interpretation |
|---|---:|---:|---|
| GHZ-15 Garnet | 0.50985 | 0.48957 | Inconclusive |
| GHZ-20 Emerald | 0.37692 | 0.35663 | Inconclusive |
| Cluster-22 Emerald | 0.47217 | 0.44512 | Inconclusive |
| Cluster-24 Emerald | 0.43701 | 0.40997 | Inconclusive |
| Cluster-22 witness, 13 Dec Emerald | 0.47046 | 0.44341 | Inconclusive |
| Cluster-22 references + witness, 13 Dec Emerald | 0.42139 | 0.39434 | Inconclusive |

Simulated mitigation feasibility is not a measured improvement. GHZ-5 tomography has ten fresh runs. [Matched controls](LAGRANGE_ERRORS.md) cannot separate preparation from readout. The Mermin interpretation remains conditional on local measurements. The dominant causal error source remains unresolved. Neither a failed pilot nor a theoretical witness proves a maximum attainable hardware size.

Review [GHZ reconciliation](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/results/processed/ghz/RECONCILIATION_REPORT.md) before final export.
