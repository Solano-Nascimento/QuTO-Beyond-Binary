# Scalability and bonus directions

> **13 December 2026** · Review copy based on the integrated archives at `e4d7b0b` (PRs #5 and #8). The team has yet to confirm the final links and submit the Google Form.

| Method | Number of settings |
|---|---:|
| Full local Pauli tomography | 3^n |
| Original GHZ witness | 2 |
| Modular GHZ witness | k + 1 (full filter: n + 1) |
| Two-color linear cluster witness | 2 |

For n=100 and n=1,000, the original GHZ and two-color witnesses still use two settings; the full modular witness uses 101 and 1,001. These are setting counts, not guaranteed shot budgets, accuracy, execution costs or hardware entanglement capacities.

The team's GHZ simulation reaches 50 qubits in a synthetic noise model, separately from the real 14-qubit GHZ and 20-qubit cluster confirmation series. Do not extrapolate synthetic results to hundreds or thousands of physical qubits as observed hardware performance. See [GHZ noise scaling notebook](../notebooks/ghz_noise_scaling.ipynb) and [simulation summary](../results/simulated/ghz/ghz_noise_scaling_summary.csv). The [cluster scaling study](../docs/research/CLUSTER_SCALING.md) and [trade-off study](../docs/research/CLUSTER_TRADEOFF.md) explore alternative estimators and redundant readout under model assumptions.

## Bonus evidence status

Scalable measurement settings, modular filtering and hardware-aware preparation are documented. Experimental identification of the dominant limiting error is not yet demonstrated; the [LAGRANGE controls](LAGRANGE_ERRORS.md) test only one edge and one additional duration. Failed GHZ-20 and Cluster-22/24 configurations do not establish a fundamental device ceiling.

See [Hardware optimization](HARDWARE_OPTIMIZATION.md) and [Limitations](LIMITATIONS.md).
