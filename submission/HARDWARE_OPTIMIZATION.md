# Criterion 2 — Hardware-aware implementation

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

| Device / state | Recorded approach |
|---|---|
| LAGRANGE GHZ-5 | Star topology centered on QB3; 4 native CZ per basis circuit |
| LAGRANGE Cluster-5 | Move logical information through center; 6 native CZ, depth 14, remap readout to logical order |
| Garnet GHZ | Hardware-aware connected tree, fixed physical mapping, measured edge-quality ranking |
| Emerald Cluster-20 | Connected path, commuting CZ edges scheduled in two parallel layers, 19 CZ, compiled depth 5, no SWAPs |
| Garnet GHZ-10 basis | Four targets, nine CZ gates each, no swaps, depths 10/11 for Z/X |
| Garnet Cluster-15 | Two CZ layers, 14 CZ gates, depth five, zero routing overhead |
| Emerald Cluster-21 | QB16 endpoint, two CZ layers, 20 CZ gates, depth five, no swaps |
| Emerald Cluster-22 | Selected QB8 extension, 21 CZ gates in two layers, depth five, inconclusive |

The [matched GHZ-10 experiment](PART_2_RESONANCE.md#flexibility) used rooted tree order and matched preparation hashes within each Z/X pair. The root rotation selected the sign. An optional flip on logical qubit zero changed the accepted Z endpoints. All four pooled bounds passed with family-wise control.

The [Cluster-22 screen](../docs/research/CLUSTER_PACKING.md#matched-cluster-22-screening-on-emerald-c4624b70) compared QB15 and QB8 against the Cluster-21 control. The selected QB8 path passed screening but missed the prespecified pooled test in ten independent jobs. No pilot shots entered confirmation.

## Quantified Garnet comparison

| Qubits | Naive CZ | Optimized CZ | Reduction | Naive depth | Optimized depth |
|---:|---:|---:|---:|---:|---:|
| 10 | 15 | 9 | 40.0% | 24 | 9 |
| 15 | 29 | 14 | 51.7% | 41 | 11 |
| 20 | 49 | 19 | 61.2% | 65 | 15 |

The archived naive/optimized hardware comparison measured Z endpoint population, not a full witness. It demonstrates resource reduction and preparation diagnostics, not GME at those sizes. See [hardware results notebook](../notebooks/hardware_results.ipynb), [comparison plot](../results/naive_vs_optimized_garnet.png) and [compilation preflight](../results/processed/preflight_garnet.csv).

## Measurement sophistication

Full modular GHZ filtering isolates endpoint coherence while avoiding full tomography's exponential settings. Shot allocation between Z and equatorial settings, fixed preparation and wiring, and complete raw histograms support meaningful comparisons. See [offline validation report](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/results/processed/ghz/modular_witness_validation/handoff_report.md).

## Controlled validation

The [LAGRANGE study](LAGRANGE_ERRORS.md) compared a 120 ns idle and two
native CZ gates in ten randomized blocks. QB4 had the highest measured
1 → 0 SPAM rate (4.23%). Neither primary paired contrast excluded zero.
Prioritize assignment characterization before changing the preparation.
The study does not demonstrate a dominant causal mechanism.

### LAGRANGE measurement timing

The [120 ns controls](LAGRANGE_ERRORS.md) gave baseline minus idle 0.015430 (97.5% interval −0.003885 to 0.034745) and idle minus CZ pair −0.014258 (−0.037277 to 0.008761). The assignment-channel model predicts loss 0.225195 against baseline deficit 0.278906. This ratio describes GHZ witness sensitivity under transfer assumptions. It cannot be assigned to Cluster-5 or every tomography basis.

[Separable controls](QB5_LOCALIZATION.md) probed QB4 timing and phase across 10 randomized jobs of 52 circuits. Neither primary contrast established the mechanism. In the [paired GHZ study](QB5_OPTIMIZATION.md) a barrier delayed the QB4 analyser by 60 ns to align it with QB5. The local schedules preserved the readout trigger, four CZ gates, ideal probabilities and measurement wiring. The resulting 55.42% decrease in signed context contrast passed the prespecified absolute-reduction and score-preservation checks. This adjustment targets measurement consistency. No assignment inversion or outcome filtering was used.

Our [stabilizer diagnostics](../docs/research/CLUSTER_DIAGNOSTICS.md) and [readout checks](../docs/research/CLUSTER_READOUT.md) identified inconsistencies with independent readout. We have no controlled experimental attribution of a dominant error. Keep processed scenarios outside the raw tables.

The [team roadmap](../docs/team/TEAM_PROGRESS.md) includes generator-failure analysis on existing Emerald data, offline LAGRANGE leaf/schedule comparisons and interleaved baseline/candidate experiments at equal size and shot budget. Change one factor at a time; save calibration and submitted circuits, and account for reference shots. A correlation with calibration metrics is not experimental identification of a dominant causal error. Readout-aware GHZ-15 and mitigation remain conditional on resources and validation.

Offline flexibility tools now cover 2D cluster states and large stabilizer sweeps. Dynamical decoupling uses Qiskit's scheduled `PadDynamicalDecoupling` pass in a preflight; no hardware DD result is claimed until native durations and idle mapping are verified on the live backend.
