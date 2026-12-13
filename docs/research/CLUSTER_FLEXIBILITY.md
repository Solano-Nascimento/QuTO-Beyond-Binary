# Cluster flexibility | Garnet pilot, 13 December 2026

[Integrated Part 2 evidence at PR 23](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/4c37b2dc3cb45419bd66d37b0807b6e1e0bb5b4d/submission/PART_2_RESONANCE.md) includes four GHZ-10 targets and Cluster-15. The proposed scale/flexibility weights are 30/10, pending team approval. The separate Cluster-12 family below is hardware evidence for review.

## Confirmation complete

The [pilot](../../results/raw/garnet_cluster12_family_20261213-100109) passed 8/8 and was excluded. The [fresh series](../../results/raw/garnet_confirm_cluster12_20261213-101407) contains ten distinct IDs, 16 settings per job and 4,096 shots per setting. All 655,360 shots entered analysis. The native fingerprints match the pilot. Calibration requested was 07812df3-2b4e-485c-869d-c38f5e4afb33. The shared runner stores histograms in submitted order without independently returned names or calibration.

The eight simultaneous lower limits subtract sqrt(ln(160)/40960) from each half-credit mean. They range from 0.633022 to 0.651100. All eight pass. Three-bit label accuracy is 89.40% in the even setting and 87.24% in the odd setting. [Review table](../../results/processed/cluster_diagnostics/garnet_family.csv) · [Plots](../../results/processed/cluster_diagnostics/scale_and_family.png). Run `python -m src.challenge_evidence` to reproduce them. These eight targets share ten jobs, not eighty.

## Protocol

[Manual runner](../../src/hardware/cluster_family.py) uses the same 12 physical sites for all eight targets. For label bits b0, b1, b2 (least significant first), apply Z at both centers 4i and 4i+1 whenever bi is one. Implement this by preparing minus instead of plus with Ry(-pi/2) before the same two CZ layers. Z commutes with CZ. Two distinct labels give unequal eigenvalues of at least one Hermitian stabilizer and hence orthogonal ideal states. The eight-state Gram matrix is identity. These targets are locally equivalent, so this demonstrates flexibility within a graph basis rather than eight entanglement classes.

Only X-basis outcomes at marked sites are inverted when scoring a target. This changes exactly the corresponding generator signs. Local Z conjugation preserves every biseparable cut, so the [half-credit bound](CLUSTER_PACKING.md) remains 0.5. The preassigned target is fixed before sampling. The primary family test requires all eight raw half-credit scores minus sqrt(ln(8/0.05)/4096) to exceed 0.5. Bonferroni covers the eight comparisons under the usual common-preparation, trusted-measurement and independent-shot assumptions. The ordinary two-color scores are descriptive. No shots are discarded.

For each color separately decode the signs at sites 0,4,8 or 1,5,9. The confusion matrices have prepared labels on rows and inferred labels on columns. Accuracy describes distinguishability in this measurement. It does not measure pairwise density-matrix overlaps or establish exact orthogonality of noisy outputs.

## Offline evidence and reproduction

Ideal simulation of compiled mock circuits passed all eight targets and all 56 off-target tests. Each native mock circuit had depth six, 11 CZ and zero extra routing CZ. The global warning about different preparation prefixes is expected. The runner requires eight distinct prefixes and equality within each pair. With synthetic 1% symmetric measurement flips and 0.006 CZ depolarization, all eight simultaneous lower limits exceeded 0.5 (minimum 0.66451). Label accuracies were 90.23% and 89.36%. This is one synthetic seed, not a Garnet calibration forecast.

From the activated project environment, run only the desired mode. Offline requires no credentials. Live checks compilation only. The operator controls the paid submission.

~~~powershell
python -m src.hardware.cluster_family --offline
python -m src.hardware.cluster_family --collect results/raw/garnet_confirm_cluster12_20261213-101407
~~~

No new submission is required. Review the submitted-order assumption before adding any organizer rows. Keep the Emerald scale work separate.
