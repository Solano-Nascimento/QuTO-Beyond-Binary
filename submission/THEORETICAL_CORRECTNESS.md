# Criterion 1 — Theoretical correctness

> **Submission preparation snapshot — 13 December 2026.** Review draft, not a submitted Google Form. Integration baseline: `dc49915`. GHZ evidence awaiting [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) is linked to immutable commit `ccc6d5c`. Original files remain unchanged.

The target is genuine multipartite entanglement (GME), i.e. exclusion of biseparable states. These are trusted-device fidelity witnesses, not device-independent Bell tests.

## Fidelity threshold

For a GHZ target, the maximum squared Schmidt coefficient across every nontrivial bipartition is 1/2. For a connected graph-state target, the Schmidt spectrum across each nontrivial cut is flat with rank at least two. The fidelity of any biseparable mixture to either corresponding target cannot exceed 0.5. A valid fidelity lower confidence bound above 0.5 is sufficient for GME under the measurement assumptions.

| Method | Score | Settings |
|---|---|---:|
| GHZ two-setting | F ≥ P_Z + P_X − 1 | 2 |
| GHZ modular | F ≥ (P_Z + C_k − D)/2 | k + 1 |
| Linear cluster two-color | F ≥ P_even + P_odd − 1 | 2 |

P_Z is the total probability of the two computational endpoints; P_X is the all-X even-parity probability. The GHZ endpoint and parity projectors commute and intersect in the GHZ target projector. The modular coherence filter C_k uses signed equatorial parity averages; D subtracts unwanted complementary-pair populations. At k=n the residue correction is zero and the estimator equals ideal target fidelity in expectation. See [GHZ certification proof](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/GHZ_CERTIFICATION.md) and [modular witness derivation](../STAGE_1.md) for the precise definitions and sign conventions.

The cluster color projectors commute and their intersection is the target stabilizer projector. Each probability counts a shot as passing only when every generator of that color passes; the denominator includes every shot. See [cluster proof](../README_CLUSTER.md) and [implementation](../src/cluster_two.py).

## Statistics and loopholes

Compute the mean of complete independent repetitions, sample SD (ddof=1), and challenge margin (mean − 0.5)/SD. The margin is descriptive, not a Gaussian significance or confidence level. The historical Z/X witness uses a union-bound Hoeffding penalty; modular and cluster analyses use their respective direct one-sided Hoeffding bounds. Do not silently substitute confidence conventions.

Common preparation, logical bit order, trusted local rotations, complete histograms, independent shots and calibration consistency are central assumptions. Compilation hashes and regression tests constrain several failure modes; they do not prove physical noise is identical. A classical incoherent mixture can have P_Z=1 without GME, so endpoint population alone is not certification.

**Evidence:** [GHZ archive notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/ccc6d5cfa194f7b954f9cd75147f17cc202c22e2/notebooks/ghz_submission_reproduction.ipynb) · [Cluster-5 audit](../src/cluster5_audit.py) · [regression tests](../tests/test_cluster5_audit.py) · [Limitations](LIMITATIONS.md).
