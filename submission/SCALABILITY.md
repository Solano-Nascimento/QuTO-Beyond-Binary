# Scalability and bonus directions

> **Submission preparation snapshot — 13 December 2026.** Review draft, not a submitted Google Form. Integration baseline: `dc49915`. GHZ evidence awaiting [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) is linked to immutable commit `ccc6d5c`. Original files remain unchanged.

| Method | Number of settings |
|---|---:|
| Full local Pauli tomography | 3^n |
| Original GHZ witness | 2 |
| Modular GHZ witness | k + 1 (full filter: n + 1) |
| Two-color linear cluster witness | 2 |

For n=100 and n=1,000, the original GHZ and two-color witnesses still use two settings; the full modular witness uses 101 and 1,001. These are setting counts, not guaranteed shot budgets, accuracy, execution costs or hardware entanglement capacities.

The team's GHZ simulation reaches 50 qubits in a synthetic noise model, separately from the real 14-qubit GHZ and 20-qubit cluster confirmation series. Do not extrapolate synthetic results to hundreds or thousands of physical qubits as observed hardware performance. See [GHZ noise scaling notebook](../notebooks/ghz_noise_scaling.ipynb) and [simulation summary](../results/simulated/ghz/ghz_noise_scaling_summary.csv). The [cluster scaling study](../docs/research/CLUSTER_SCALING.md) and [trade-off study](../docs/research/CLUSTER_TRADEOFF.md) explore alternative estimators and redundant readout under model assumptions.

## Bonus evidence status

Scalable measurement settings, modular filtering and hardware-aware preparation are documented. Experimental identification of the dominant limiting error is not yet demonstrated; the team plans controlled comparisons, not causal conclusions from a single pilot. Failed GHZ-20 and Cluster-22/24 configurations do not establish a fundamental device ceiling.

See [Hardware optimization](HARDWARE_OPTIMIZATION.md) and [Limitations](LIMITATIONS.md).
