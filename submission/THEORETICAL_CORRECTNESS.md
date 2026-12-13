# Criterion 1 — Theoretical correctness

> **13 December 2026** · [Public submission branch](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz)

The target is genuine multipartite entanglement (GME), i.e. exclusion of biseparable states. The fidelity and half-credit tests assume trusted measurements. The [Mermin comparison](MERMIN.md) separately assumes local measurements.

## Fidelity threshold

For a GHZ target, the maximum squared Schmidt coefficient across every nontrivial bipartition is 1/2. For a connected graph-state target, the Schmidt spectrum across each nontrivial cut is flat with rank at least two. The fidelity of any biseparable mixture to either corresponding target cannot exceed 0.5. A valid fidelity lower confidence bound above 0.5 is sufficient for GME under the measurement assumptions.

| Method | Score | Settings |
|---|---|---:|
| GHZ two-setting | F ≥ P_Z + P_X − 1 | 2 |
| GHZ modular | F ≥ (P_Z + C_k − D)/2 | k + 1 |
| Linear cluster two-color | F ≥ P_even + P_odd − 1 | 2 |

P_Z is the total probability of the two computational endpoints; P_X is the all-X even-parity probability. The GHZ endpoint and parity projectors commute and intersect in the GHZ target projector. The modular coherence filter C_k uses signed equatorial parity averages; D subtracts unwanted complementary-pair populations. At k=n the residue correction is zero and the estimator equals ideal target fidelity in expectation. See [GHZ certification proof](../docs/research/GHZ_CERTIFICATION.md) and [modular witness derivation](../docs/research/STAGE_1.md) for the precise definitions and sign conventions.

The cluster color projectors commute and their intersection is the target stabilizer projector. Each probability counts a shot as passing only when every generator of that color passes; the denominator includes every shot. See [cluster proof](../docs/research/README_CLUSTER.md) and [implementation](../src/cluster_two.py).

The [half-credit witness](../docs/research/CLUSTER_PACKING.md) used for Cluster-15 and Cluster-21 gives a color score of 1 for no failures, ½ for two or more failures including disjoint generator supports, and 0 otherwise. The sum of the color means minus one has biseparable ceiling ½. It is a GME score rather than a fidelity estimate. The same rule failed to certify the fresh Cluster-22 series.

For the [four GHZ-10 targets](PART_2_RESONANCE.md#flexibility), conjugating by local Paulis changes the accepted Z endpoints and X parity while preserving the fidelity threshold. All four passed the simultaneous pooled test. This does not measure pairwise overlap of the prepared mixed states.

## Statistics and loopholes

Compute the mean of complete independent repetitions, sample SD (ddof=1), and challenge margin (mean − threshold)/SD, using 8√2 for Mermin and 0.5 for the other rows. The margin is descriptive, not a Gaussian significance or confidence level. The historical Z/X witness uses a union-bound Hoeffding penalty; modular and cluster analyses use their respective direct one-sided Hoeffding bounds. Do not silently substitute confidence conventions.

Common preparation, logical bit order, trusted local rotations, complete histograms, independent shots and calibration consistency are central assumptions. Compilation hashes and regression tests constrain several failure modes; they do not prove physical noise is identical. A classical incoherent mixture can have P_Z=1 without GME, so endpoint population alone is not certification.

**Evidence:** [GHZ archive notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/notebooks/ghz_submission_reproduction.ipynb) · [Cluster-5 audit](../src/cluster5_audit.py) · [regression tests](../tests/test_cluster5_audit.py) · [Limitations](LIMITATIONS.md).
