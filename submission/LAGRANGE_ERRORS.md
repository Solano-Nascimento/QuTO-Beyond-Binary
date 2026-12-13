# LAGRANGE · GHZ-5 error-source investigation

## Protocol and estimands

This diagnostic uses the same four-CZ preparation and logical-to-physical
order QB3, QB1, QB2, QB4, QB5 as the frozen GHZ-5 protocol. It does not
replace, pool with or correct any confirmation series. No additional
tomography was performed.

Each of ten jobs contains 38 circuits in an independently shuffled order
(Python Random, seed 51338 + one-based block number). Each circuit has
512 shots. The six GHZ settings measure Z and X under three conditions
between all-wire barriers after the native prefix and before identical
analysis rotations. The baseline has no added operation. The idle waits on
all five wires. The driven arm applies CZ twice on QB1–QB3. Its ideal
product is identity. Statevector checks verify all 38 ideal distributions
against their target pass conditions.

The other 32 settings prepare every computational string using π rotations
on the selected bits and read out in Z. Each assignment row averages 5,120
shots. Outcomes use c4…c0. For each bit and direction, marginal error rates
average uniformly over the 16 spectator patterns (81,920 shots). Wilson
intervals are approximate marginal shot-level intervals. They omit
between-job drift, multiplicity and correlations. Assignment includes
initialization and X preparation errors, so it is a SPAM diagnostic.

## Timing and provenance

Calibration `78ca3e2f-e0df-4052-97f9-9072f9c10c58` gave 60 ns per CZ.
The live-calibrated IQM standard compiler produced the following readout
start indices in every randomized order at 2 GHz.

| Basis | Baseline | Idle | CZ pair |
|---|---:|---:|---:|
| Z | 720544 | 720784 | 720784 |
| X | 720576 | 720816 | 720816 |

The pair adds two 120-sample coupler flux pulses and corresponding drives.
The matched idle adds exactly 240 samples, with no added pulses. A first
offline check of a nanosecond-unit delay rounded up to 248 samples. Encoding
the duration in seconds avoided that rounding before any submission.
The [preflight](../results/processed/lagrange/error_study/preflight.json)
records active channel timing, sample counts, order and native digests.
Each returned circuit batch was checked against its submitted definition.
These are local pulse schedules under the live calibration. The server
did not return independently measured analog waveforms. The idle control
assumes the production compiler respects the same scheduling semantics.

## Analysis

Use W = P_Z + P_X − 1, with endpoints in Z and even parity in X. Subtract
within jobs, then average the ten paired differences. Positive values mean
loss. The two primary contrasts use two-sided Student t intervals with
9 degrees of freedom at 97.5% each (Bonferroni family coverage at least
95% under the model). Other block intervals are exploratory 95%. This
assumes independent, approximately normal job differences. Randomizing
circuit order reduces systematic order effects but cannot remove drift.

Apply each block's full conditional assignment matrix to two ideal
distributions, equal endpoint weights in Z and uniform even strings in X.
The model preserves within-shot correlations and assumes the measured
classical error channel transfers to both bases. It does not invert counts.
The difference from ideal under that model and the residual to observed W
are descriptive. The added idle samples only a 120 ns perturbation.
The driven contrast includes coherent cancellation, compensation and
crosstalk. Neither contrast identifies the infidelity of one native CZ.
Do not add these perturbations to the model loss as independent components.

[Notebook](../notebooks/lagrange_error_study.ipynb) ·
[Raw records](../results/raw/lagrange_error_study) ·
[Block values](../results/processed/lagrange/error_study/blocks.csv) ·
[Intervals](../results/processed/lagrange/error_study/contrasts.csv) ·
[SPAM](../results/processed/lagrange/error_study/spam.csv) ·
[Assignment matrix](../results/processed/lagrange/error_study/assignment.csv)

## Results · 13 December 2026

All ten distinct jobs returned 512 shots for each of 380 circuits,
194,560 shots in total. Provider execution timestamps sum to 77.721118 s.
All measurements were retained without post-selection or readout mitigation.

| Condition | P_Z | P_X | W | W sample SD |
|---|---:|---:|---:|---:|
| Baseline | 0.827344 | 0.893750 | 0.721094 | 0.015889 |
| Idle | 0.823633 | 0.882031 | 0.705664 | 0.015408 |
| CZ pair | 0.827539 | 0.892383 | 0.719922 | 0.023187 |
| Ideal input plus measured SPAM model | 0.873535 | 0.901270 | 0.774805 | 0.010265 |

| Paired witness loss | Mean | Interval | Level |
|---|---:|---:|---:|
| Time, baseline − idle | 0.015430 | [−0.003885, 0.034745] | 97.5% |
| Driven, idle − pair | −0.014258 | [−0.037277, 0.008761] | 97.5% |
| Combined, baseline − pair | 0.001172 | [−0.021703, 0.024047] | 95% |
| Model loss from ideal | 0.225195 | [0.217852, 0.232538] | 95% |
| Model − baseline | 0.053711 | [0.038586, 0.068835] | 95% |

Neither primary loss is resolved at the adjusted level. A negative driven
estimate does not establish a beneficial CZ effect. The small combined
estimate also cannot establish equivalence. The apparent X-only idle loss
is exploratory and was not a primary comparison.

| Physical site | 0 → 1, % (95%) | 1 → 0, % (95%) |
|---|---:|---:|
| QB1 | 0.95 (0.88–1.02) | 2.54 (2.44–2.65) |
| QB2 | 0.80 (0.74–0.87) | 3.90 (3.77–4.03) |
| QB3 | 1.10 (1.03–1.17) | 2.23 (2.13–2.34) |
| QB4 | 1.91 (1.82–2.01) | 4.23 (4.10–4.37) |
| QB5 | 1.27 (1.20–1.35) | 3.21 (3.09–3.34) |

SPAM is the strongest lead for further optimization. QB4 has the highest
observed marginal errors in both directions. The ratio of mean modeled
loss to mean observed deficit is 0.225195 / 0.278906 = 80.7%. This is
a model comparison, not a causal fraction. The residual is positive.
Preparation, readout, relaxation during measurement and analysis rotations
are not separated. The added pair probes just one edge and the short idle
does not measure decoherence throughout preparation. A dominant mechanism
is therefore **unresolved**. The result cannot be generalized to the
routed Cluster-5 state or all tomography settings. No Level 5 claim.

![Directional assignment errors and paired contrasts](../results/processed/lagrange/error_study/contrasts.png)

![Conditional assignment matrix](../results/processed/lagrange/error_study/assignment.png)
