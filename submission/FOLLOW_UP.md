# Follow-up protocols and offline diagnostics

## LAGRANGE error attribution · archived protocol

[Executed once as ten randomized blocks](LAGRANGE_ERRORS.md). No repeat planned.

Use ten randomized blocks at 512 shots per circuit. Each block contains
32 computational-basis inputs measured in Z and six matched GHZ settings.
The basis inputs give both conditional assignment rates per qubit and
joint errors by spectator pattern. Preparation X error contaminates this
SPAM estimate. Retain the full conditional matrix and raw witness.

For each of Z and X, start with the locked GHZ-5 star prefix. Compare
baseline, two consecutive CZs on QB3–QB1 (ideal identity), and an idle
on those wires of the measured two-CZ duration. Fence both sides and
synchronize all five wires. Rotate the chosen edge only in a separate study.
Verify pulse schedules, equal elapsed time, absence of compiler cancellation,
identical final rotations and calibration before interpreting contrasts.
Stop if delays, schedule inspection or calibration lock are unavailable.

Compute baseline minus idle for time-dependent loss and idle minus CZ-pair
for excess driven loss. Report P_Z and P_X separately and the paired witness
contrasts with block-level sample SD and two-sided t intervals (9 df,
Bonferroni 97.5% each for the two primary contrasts). Give Wilson intervals
for assignment errors. Check whether applying the observed assignment
matrix to ideal Z and X distributions explains the measured loss. This
sensitivity check assumes transferable classical errors. It cannot isolate
coherent cancellation, drift, crosstalk or individual gate infidelity.

38 circuits × 10 blocks = 194,560 shots, ten proposed jobs, roughly
82–85 execution seconds extrapolating historical throughput. Reprice
after scheduling and require separate authorization.

## Garnet GHZ basis · ideal targets only

Run `python -m src.final_diagnostics` from the root to check the Gram
matrix, ideal adapted witnesses and four physical CZ edges against the
archived GHZ-13 pilot calibration. Logical q0..4 map to QB9, QB4, QB8,
QB10, QB14. Apply a root Y rotation and four CZs sandwiched by opposite
leaf Y rotations. Implement the minus sign by root X and Y π rotations,
then optionally flip q0. Rotations use the corresponding PRX axes.
Z/X depths including readout are 7/8, 8/9, 7/8 and 9/10 respectively
for plus, minus, flipped plus and flipped minus. These are offline
circuit depths. Verify live native serialization before any hardware run.

Undo the q0 bit flip in Z and swap the accepted X parity for minus.
The sum of these pass probabilities minus one bounds target fidelity
by local unitary equivalence. Use ten randomized blocks, one independent
job per target per block, two settings × 1,024 shots, 40 jobs and
81,920 shots total. Report mean, sample SD and standardized margin per
target. Require pooled two-setting Hoeffding lower > 0.5 at alpha 0.0125
per target to control the family at 5%. An identity ideal Gram matrix
does not establish orthogonal noisy outputs.

Proposed hard budget **40 Resonance credits total**, at most one per job,
zero authorized now. This is a spending ceiling, not a quoted tariff.
At the archived GHZ-13 rate of 29.24 s per 81,920 shots allow roughly
30 QPU seconds before overhead. Require a verified tariff and worst-case
cost within both caps first. Stop for price, calibration, mapping, wiring
or fingerprint drift, partial counts, failed jobs or ambiguous submission.
Never retry automatically or report incomplete blocks as confirmation.

## Emerald · measured generator diagnostics

[All 66 generators](emerald_generators.csv) use the measured parity of
X_i with the neighboring Z bits on the linear path, q0 rightmost.
Generator indices start at zero. The 20-qubit rows pool ten fresh
confirmation runs. The 22/24 rows use one exploratory paired batch.
Wilson intervals are marginal shot-only 95% intervals, without correction
for inspection of many generators, within-shot dependence or drift.

| Size | Highest failure rates by generator and physical center |
|---|---|
| 20 | 17 QB43 4.98%, 18 QB49 4.88%, 13 QB45 4.56% |
| 22 | 7 QB18 4.61%, 9 QB34 4.59%, 11 QB48 4.37% |
| 24 | 11 QB49 5.44%, 16 QB18 5.32%, 6 QB45 4.81% |

QB49, QB18 and QB45 recur in the upper ranks. Inspect their neighboring
edges and assignment errors alongside the centers. Different layouts,
shared bits and the joint all-generators pass rule prevent assigning
the larger-state failures to any one qubit or multiplying marginal rates.
