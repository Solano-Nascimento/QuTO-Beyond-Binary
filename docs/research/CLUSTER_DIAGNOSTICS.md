# Emerald cluster diagnostics · 13 December 2026

**Follow-up.** The [readout study](CLUSTER_READOUT.md) found local contradictions with the independent assignment model. Treat the predictions below as sensitivity estimates only.

Run `python -m src.cluster_diagnostics calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json` from the repository root with the local IQM snapshot for calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`. The script reads the [ten Cluster-20 jobs](../../results/raw/cluster_confirmation/emerald20_v1) and the [single joint pilot](../../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a). The earlier Cluster-20 pilot is excluded. No provider connection is needed.

| Target | Shots per basis | Raw score | Ideal preparation with calibrated readout | Model minus raw |
|---|---:|---:|---:|---:|
| 20 | 40,960 | 0.54641 | 0.55432 | 0.00791 |
| 22 | 4,096 | 0.47217 | 0.50403 | 0.03186 |
| 24 | 4,096 | 0.43701 | 0.46268 | 0.02567 |

The [generator table](../../results/processed/cluster_diagnostics/generators.csv) lists the X center, Z neighbors, empirical failure rate and frequency of being the only failed check in that setting. A failed check involves its entire support. It cannot identify a faulty center. Cluster-20 has the largest marginal failure at QB43 (4.98%), Cluster-22 at QB18 (4.61%) and Cluster-24 at QB49 (5.44%). QB18 with QB10 and QB26 also fails in 5.32% of Cluster-24 shots in its setting.

## What changed between 22 and 24?

Match a generator by its physical X center and unordered Z neighbors, even when the path reverses. There are 19 matches. For each basis, split rejected shots into those failing any shared check and those failing only outside that group. Add the probabilities across the two bases to obtain the [score loss](../../results/processed/cluster_diagnostics/comparison.csv) relative to one.

| Target | Any shared failure | Only other failures | Total loss |
|---|---:|---:|---:|
| 22 | 0.49268 | 0.03516 | 0.52783 |
| 24 | 0.49536 | 0.06763 | 0.56299 |

Of the 144 additional rejected counts at 24, 133 passed every shared check (92.36% of the difference). These are differences of totals from separate circuits. The three unmatched checks at 22 and five at 24 involve different local neighborhoods. The split assigns overlapping failures to the shared group first. It does not isolate a causal effect of adding two qubits. All checks remain in the witness.

## Model and next decision

Given perfect preparation, the Z outcomes in either setting are independent fair bits and each X outcome is the XOR of neighboring Z outcomes. Under independent asymmetric assignment errors a = P(1|0), b = P(0|1), the expected parity sign on one support is the product of (1−a−b) plus the product of (b−a). The joint pass calculation propagates the true Z bit and its flip between adjacent checks, so a shared bit is sampled only once. Tests compare this calculation with complete enumeration.

The model ignores calibration uncertainty, drift, correlated readout and gate errors. Its predictions are neither certified scores nor physical upper bounds. The measured gap cannot be assigned uniquely to preparation errors.

An exploratory 22-site path from `src.cluster_emerald.choose` (beam width 2,048, multiply PRX and CZ infidelities by 0.5 during search only) gives an ideal-preparation prediction of 0.52551. Its summed CZ infidelity proxy rises from 0.0505 to 0.0697. This proxy is a sum of edge metrics, not a failure probability.

    QB9 QB8 QB16 QB24 QB25 QB17 QB18 QB26 QB34 QB35 QB43 QB44 QB50 QB51 QB45 QB37 QB29 QB21 QB22 QB30 QB31 QB39

At 4,096 shots per setting the current one-sided penalty is 0.02704. Even the alternative prediction is below the score required to clear the limit in expectation. Increasing shots alone cannot move a population score below 0.5 above the threshold.

## Gate sensitivity

The [offline sweep](../../results/processed/cluster_diagnostics/gate_sensitivity.csv) scales calibrated PRX and CZ infidelities together while keeping readout fixed. It uses the existing Clifford model with two CZ layers, seed 42, 131,072 shots per setting and no added idle or crosstalk terms. The factors are scenarios, not confidence intervals.

| Gate error scale | Original 22 | Alternative 22 |
|---|---:|---:|
| 0.5 | 0.46347 | 0.47205 |
| 1.0 | 0.42921 | 0.42427 |
| 1.5 | 0.39426 | 0.37720 |

The ranking changes with the assumed gate error. At nominal scale the control predicts 0.48238 for Cluster-20 versus 0.54641 measured. This systematic gap exceeds Monte Carlo sampling errors (~0.0017). Do not select a hardware candidate from this model alone. Next, test sensitivity to asymmetric readout drift and compare against held-out references. Keep LAGRANGE validation separate.
