# Emerald scale | 13 December 2026

## Resume here

The integration branch has newer evidence than the local feature/cluster-states checkout at 81186a8. This review uses the [integration commit a5e4913](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/a5e4913a422488f19649ef3a340ef536e0facb7b). Keep earlier partial runs and the one-run replacement separate. Do not resume them or duplicate the completed acquisitions. The [integrated Part 2 table](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/a5e4913a422488f19649ef3a340ef536e0facb7b/submission/PART_2.csv) already includes Cluster-21.

From the project root run `python -m src.emerald_scale_audit`. This offline command reads Git objects directly. It needs the integration commit available locally. It checks matching physical paths through QB16, requested and returned calibration, names, 20 distinct IDs, successful results, 4,096 shots per setting and agreement with archived lower limits. Preserve local untracked archives before any branch integration.

| Fresh acquisition | Original mean | Original lower | Half-credit mean | Half-credit lower |
|---|---:|---:|---:|---:|
| [21 via QB16](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/a5e4913a422488f19649ef3a340ef536e0facb7b/results/raw/cluster_confirmation/emerald21_v2_c4624b70) | 0.492529 | 0.483977 | 0.521509 | 0.512957 |
| [22 via QB8](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/a5e4913a422488f19649ef3a340ef536e0facb7b/results/raw/cluster_confirmation/emerald22_qb8_c4624b70) | 0.475317 | 0.466765 | 0.505334 | 0.496782 |

Each series has ten jobs and 81,920 shots on calibration c4624b70-b1e9-4087-b01e-8aee0dd59b8e. Only 21 clears the one-sided 95% threshold with [half credit](CLUSTER_PACKING.md). This is a conditional GME test under trusted measurements, common preparation and independent sampling. The 22-site pilot scored 0.520386 on QB8 and 0.491699 on QB15. Exclude both from confirmation.

## Where the score fell

For each shot, compute loss as one minus payoff. First evaluate the loss on the twenty unchanged centers (logical 0 through 19). Then subtract this from the full loss to get the signed increment of the remaining checks. This is diagnostic accounting only. A second disjoint failure can reduce loss. Never omit checks for certification.

| Score loss | 21 | 22 | Increase |
|---|---:|---:|---:|
| Common centers | 0.451233 | 0.458191 | 0.006958 |
| Remaining increment | 0.027258 | 0.036475 | 0.009216 |

Separate acquisition times and measurement context can confound the difference. Avoid attributing it entirely to QB8. Closing the 0.003218 gap by sampling alone would require 26 fresh equal jobs at exactly the observed mean. This is a sensitivity calculation, not a recommended top-up or a guarantee. Keep the ten-job decision frozen.

## Equal-shot offline screen and next decision

Run `python -m src.emerald_scale_audit --simulate` with the local 12 December quality export. The exact QB8 layout is held fixed. Five repetitions use 8,192 shots each and deterministic independent seeds per design. The metric is the mean of individual one-sided lower limits.

| Design | Mean lower | Above 0.5 |
|---|---:|---:|
| Half credit, 2 x 4,096 | 0.438654 | 0/5 |
| Random, 512 x 16 | 0.492996 | 2/5 |
| Random, 1,024 x 8 | 0.532736 | 5/5 |
| Random, 2,048 x 4 | 0.547816 | 5/5 |

This historical model uses b578d9a8, not the hardware calibration c4624b70. Its H, CZ and independent assignment proxies omit timing, context and dedicated Y rotation errors. The two estimators measure different quantities. Random draws use signed Pauli terms and a penalty based on independent masks. No sampling result is a hardware certificate.

Offline compilation passed with `python -m src.emerald_scale_audit --preflight`. IQMFakeAphrodite, seed 2117383376, 1,024 distinct masks, one common preparation, 21 CZ gates, depth five and direct wiring throughout. Use fresh unscreened masks for a prospective confirmation. Doubling the circuits added only 0.01508 to the simulated lower limit. Preserve masks, duplicates, identities and signs. Verify shot minimum, circuit limit, pricing and calibration on Emerald separately before proposing a manual run. Keep fixed-setting control and sampled shots separate. The 100-circuit cap was observed on Garnet. Do not assume it applies to Emerald.
