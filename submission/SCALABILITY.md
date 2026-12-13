# Scalability and bonus directions

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

| Method | Number of settings |
|---|---:|
| Full local Pauli tomography | 3^n |
| Original GHZ witness | 2 |
| Modular GHZ witness | k + 1 (full filter: n + 1) |
| Two-color and half-credit linear cluster witnesses | 2 |

For n=100 and n=1,000, the original GHZ and two-color witnesses still use two settings; the full modular witness uses 101 and 1,001. These are setting counts, not guaranteed shot budgets, accuracy, execution costs or hardware entanglement capacities.

The team's GHZ simulation reaches 50 qubits in a synthetic noise model, separately from the real 14-qubit GHZ and 21-qubit cluster confirmation series. Do not extrapolate synthetic results to hundreds or thousands of physical qubits as observed hardware performance. See [GHZ noise scaling notebook](../notebooks/ghz_noise_scaling.ipynb) and [simulation summary](../results/simulated/ghz/ghz_noise_scaling_summary.csv). The [cluster scaling study](../docs/research/CLUSTER_SCALING.md) and [trade-off study](../docs/research/CLUSTER_TRADEOFF.md) explore alternative estimators and redundant readout under model assumptions.

## Hardware scale and flexibility

The [Emerald series](PART_2_RESONANCE.md#what-scales-and-where-it-stops) certified Cluster-20 with the conventional two-color witness and Cluster-21 with half credit. The 21-site path used 20 CZ gates in two layers. The ten-job pooled lower limit was 0.512957, with 2/10 individual passes. Extending QB16 to QB8 kept the same two layers. All ten fresh Cluster-22 jobs were retained. The mean 0.505334 gave a pooled lower limit of 0.496782, below 0.5. The matched pilot was excluded. On Garnet, Cluster-15 passed and Cluster-16 was inconclusive. These experiments show why fixed setting count and depth alone cannot predict certification.

The [four GHZ-10 targets](PART_2_RESONANCE.md#flexibility) used the same register. Each target required two settings, for eight circuits per matched job. Ten fresh jobs gave simultaneous 95% lower bounds from 0.517888 to 0.544450. The ideal targets are mutually orthogonal. The noisy outputs were individually certified for GME at the series level, without measuring pairwise overlaps.

## Bonus evidence status

Scalable measurement settings, modular filtering and hardware-aware preparation are documented. Experimental identification of the dominant limiting error is not yet demonstrated; the [LAGRANGE controls](LAGRANGE_ERRORS.md) test only one edge and one additional duration. Failed GHZ-20 and Cluster-22/24 configurations do not establish a fundamental device ceiling.

See [Hardware optimization](HARDWARE_OPTIMIZATION.md) and [Limitations](LIMITATIONS.md).
