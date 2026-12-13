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

The ten completed jobs used 38 circuits × 512 shots × 10 blocks = 194,560 shots.

## Garnet GHZ basis · completed

The [GHZ-10 matched series](PART_2_RESONANCE.md#four-ghz-targets-on-the-same-ten-garnet-qubits) superseded the proposed GHZ-5 fallback. All four pooled GME bounds passed on ten fresh eight-circuit jobs. Ideal statevectors establish target orthogonality. Experimental output overlaps remain unknown.

## Emerald · measured generator diagnostics

[All 66 generators](emerald_generators.csv) use the measured parity of
X_i with the neighboring Z bits on the linear path, q0 rightmost.
Generator indices start at zero. The 20-qubit rows pool ten fresh
confirmation runs. The 22/24 rows use one exploratory paired batch. They exclude the [later Cluster-21 and Cluster-22 series](PART_2_RESONANCE.md#what-scales-and-where-it-stops).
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
