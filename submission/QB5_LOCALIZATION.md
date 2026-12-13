# LAGRANGE · QB5 context investigation

## Evidence before intervention

[Archived contrasts](../results/processed/lagrange/qb5/spectator.csv) are
within-job differences in QB5's ±1 marginal with a spectator in X versus Y,
averaged over the remaining settings. With QB5 in X the QB4 contrast was
+0.1061 [0.0960, 0.1162] in tomography and +0.0922 [0.0700, 0.1144] in
the original dedicated Mermin data. The next largest absolute association
in the dedicated series was QB2 (+0.0404). For QB5 in Y the QB4 contrasts
were +0.0121 and +0.0017. These exploratory 95% job-level t intervals
do not correct for selection. Tomography used fixed order. The original
Mermin data restrict global Y parity, so these are not isolated flips.

[Live calibration](../results/processed/lagrange/qb5/calibration.json)
places QB4 and QB5 drive frequencies at 3.823699 and 3.826055 GHz,
about 2.36 MHz apart. Their readout frequencies differ by 156.37 MHz.
The provider's standard assignment errors were 6.12% and 2.76%.
Frequency proximity motivates a control, but does not measure drive leakage.

The installed IQM client exposed the standard pulse compiler and a playlist
submission method. Only circuit execution and local schedule inspection
were used. Custom waveform and raw IQ permissions were not verified.
[Requesting only QB5](../results/processed/lagrange/qb5/capabilities.json)
still compiled to five acquisitions on PL-1. There was no physical
single-detector control. All experimental arms keep multiplexed readout.
No inference about server analog waveforms follows from these local schedules.

## Product references

[Reference freeze](../results/processed/lagrange/qb5/references.json).
Ten shuffled blocks of 52 × 512 shots. Root QB3 and spectator QB4 take
all four computational input pairs. QB1 and QB2 are idle in zero. QB5
starts in zero, receives Ry(−π/2), CZ with the computational root, then
Ry(+π/2). It ideally equals the root bit without entanglement. Its final
X analyser always starts 76 ns after CZ onset. For each input pair we
compare QB4 X and Y, each with normal and reversed phase, at three times.
O starts 16 ns into the 60 ns CZ, P starts with QB5 and S follows QB5
at 92 ns. N leaves QB4 unrotated. All triggers start at sample 720312
at 2 GHz. The initial waits balance preparation duration. The no-drive
control changes the ideal QB4 readout distribution. In contrast the
X/Y and phase comparisons preserve the full ideal output distribution.
The physical channel can still include state preparation, control,
population-dependent readout, temporal drift and crosstalk.

Codes in the data use R, root bit, QB4 input, underscore, slot, axis
and p or m phase. Primary effects are the root-zero O-slot X−Y contrast
averaged across QB4 inputs and its normal-minus-reversed difference.
Two-sided 97.5% paired t intervals control both comparisons at 5% under
independent normally distributed block contrasts. Other intervals are
exploratory 95%. Simultaneous and sequential comparisons also change the
interval from the QB4 analyser to readout.

## Assignment sensitivity · separate processed estimates

[Joint errors](../results/processed/lagrange/qb5/joint_errors.csv) compare
per-input joint flip frequencies to the product of the two marginal
frequencies, then average across inputs. QB4–QB5 has the largest positive
excess (0.1270% observed versus 0.0749% predicted). Shared preparation,
state dependence and drift remain possible. In [leave-one-block-out
validation](../results/processed/lagrange/qb5/validation.csv), the full
32 × 32 channel averaged 0.0234 total variation to held-out distributions
versus 0.0392 for the independent channel. Mean 2-norm condition numbers
were 1.37 and 1.28. Good conditioning does not establish transfer.

[Processed rows](../results/processed/lagrange/qb5/processed_sensitivity.csv)
apply row-vector inversion without clipping to the two original raw
witness series. Cluster outcomes are permuted from QB1,2,4,3,5 to
QB3,1,2,4,5 before inversion. No results were substituted for raw values.

| State | Raw | Product inverse (95%) | Full inverse (95%) |
|---|---:|---:|---:|
| GHZ-5 | 0.7286 | 0.9208 [0.9114, 0.9298] | 0.9404 [0.9301, 0.9511] |
| Cluster-5 | 0.5836 | 0.7592 [0.7475, 0.7716] | 0.7678 [0.7552, 0.7808] |

Percentile intervals use 2,000 independent resamples of the ten calibration
blocks and ten complete witness jobs, retaining setting pairs. They describe
observed variability, including sampling variation. They omit cross-date
transfer bias and drift. Historical Cluster calibration provenance is
incomplete. Both inverses produced negative probability mass.
In synthetic product controls passed through held-out empirical channels,
the separable GHZ boundary input |00000⟩ gave point estimates above 0.5
in 7/10 product and 4/10 full folds. The cluster control |+0+0+⟩
has ideal score 0.25 and never exceeded 0.5. These are point-estimate
crossings, not confidence rejections. Neither inverse is authorized for
certification. Inversion is not causal evidence of detector-only loss.

## Reference results and calibration boundary

The [ten job records](../results/raw/qb5/references) contain 266,240
shots, 104.450620 execution seconds and original calibration
`78ca3e2f-e0df-4052-97f9-9072f9c10c58` on all 520 settings. After the
tenth job was submitted the provider changed its default. The guard
stopped dispatch. The existing job was collected read-only, with an
alert preserved. Its own returned ID and circuit hashes match the frozen
plan. Interpret the complete analysis alongside the
[first-nine sensitivity analysis](../results/processed/lagrange/qb5/first9.csv).
There was no replacement.

| QB5 marginal contrast | All ten | First nine |
|---|---:|---:|
| Root 0, QB4 X−Y during CZ | +0.0152 [−0.0176, +0.0481] | +0.0165 [−0.0209, +0.0539] |
| Root 0, phase difference | +0.0107 [−0.0320, +0.0535] | +0.0087 [−0.0399, +0.0573] |

Neither primary interval excludes zero. Do not select phase reversal
as a validated mitigation. In exploratory **root-one** data the X−Y
contrast was −0.0477 during CZ and +0.0137 for simultaneous analysers.
The paired difference was −0.0613 [−0.0971, −0.0256] (unadjusted 95%).
This suggests sensitivity to timing for this preparation, not a unique
mechanism or an explanation of the positive GHZ association. Moving the
analyser changes both pulse overlap and time until readout. The extra
Z control is not a pure measurement-only intervention.

On the [fresh product references](../results/processed/lagrange/qb5/transfer.csv)
the mean total variation from observed histograms was 0.0732 for ideal
distributions, 0.0619 for product-channel predictions and 0.0610 for
the correlated model. The small transfer advantage cannot establish
a detector-only mechanism. These are distribution predictions on independent
data, not inverse-corrected confidence bounds.

[Reference jobs](../results/processed/lagrange/qb5/reference_jobs.csv) ·
[Intervals](../results/processed/lagrange/qb5/reference_intervals.csv) ·
[All inputs](../results/processed/lagrange/qb5/reference_detail.csv)

## Paired candidate and prespecified decision

The original GHZ schedule starts the QB4 analyser 16 ns into the 60 ns
QB3–QB5 CZ. A barrier on QB4 and QB5 delays only that analyser by 60 ns
to coincide with the QB5 analyser. Both readout triggers start at sample
720576. The same native rotations, preparation prefix, four CZs, final
wiring and ideal probabilities were checked for every context.
The [original comparison design](../results/processed/lagrange/qb5/paired.json)
was frozen before the localization series finished. Under the new calibration
`c38d03c7-007e-4baa-af4d-61ed4df78fbc`, the [renewed preflight](../results/processed/lagrange/qb5/paired_live.json)
matched the original exactly apart from calibration ID. Neither calibration
is pooled with the other for the paired test.

Ten randomized blocks of 64 × 512 shots cost an estimated 131–140 QPU
seconds (160 s ceiling). Each job contains both arms and all 32 X/Y
contexts. There are no additional historical replication jobs.
Stop before dispatch on budget, calibration, order, wiring, schedule or
hash mismatch. Stop on incomplete returns, failure or ambiguous submission.
No automatic retries, post-selection, dropped contexts or outcome-based stopping.

Define Δ as QB5 X expectation with QB4 X minus QB4 Y, uniformly averaged
over all eight other-axis combinations per side. Require positive mean
baseline Δ, a positive one-sided 95% paired t lower limit for reduction
in |Δ|, candidate pooled Mermin lower > 8√2, and one-sided 95% paired
score-change lower > −0.5. The latter is a proposed engineering tolerance,
3.125% of the algebraic maximum, not equivalence to the original score.
The same [Mermin signs and Hoeffding rule](MERMIN.md) use only the 16
even-Y contexts. The odd-Y terms expand the marginal screen. Compare every
parity moment of nonempty unchanged subsets between all pairs of contexts,
Holm-adjusted separately per arm. This tests 2,880 contrasts per arm.
Random order and no flags cannot establish locality. The candidate must
also be assessed for newly induced context dependence on other sites.
