# LAGRANGE GHZ-5 · offline tomography protocol

This optional Part 1 diagnostic leaves the certified series unchanged. Run
`notebooks/ghz5_tomography.ipynb` in the existing lagrange environment.
`python -m unittest discover -s tests -p test_ghz5_tomography.py` checks the
native plan, synthetic fidelities, an exact asymmetric +Y state, bit order,
physical projection and rejection of missing settings or shots.

## Matching the preparation

Replay the hash-checked [pilot payload](lagrange_pilot_hash_audit/FINDINGS.md)
through the last gate of GHZ_Z. The root is QB3 and leaves are QB1, QB2,
QB4 and QB5, in logical order. All 243 settings retain the same nine PRX
and four CZ gates. In the standard PRX convention this prefix gives GHZ−.
A virtual Z on QB3 restores the logical GHZ+ frame, verified against
`create_ghz(5, "star")`. Absorb it into the analyser by reversing the root
rotation for X and Y. Elsewhere measure X via Ry(−π/2), Y via Rx(π/2)
and Z directly. Map logical qj to cj. Settings list q0 first, histograms
list c4 first. No routing, mitigation or post-selection.

Do **not** fill two settings from the archive. Original X had basis rotations
combined with preparation, and even the matching Z came from a different
acquisition. Combining them would assume stationarity across calibrations
and compilation choices. Use fresh XXXXX and ZZZZZ for the paired comparison.
The ten historical witness scores average 0.72861328125 (pooled historical
95% lower 0.7017714432). Pilot selection was undocumented. No experimental
tomographic fidelity exists yet.

## Reconstruction and inference

For each of 1,024 Pauli strings P, average the parity sign on its support
over the 3^(5−weight(P)) compatible settings with equal shots. Form
ρ_lin = Σ_P ⟨P⟩P/32 by Pauli orthogonality. For a physical estimate project
the eigenvalues onto the nonnegative unit simplex in Euclidean distance.
Report both fidelities (ρ00 + ρ31,31)/2 + Re ρ0,31 with 0 and 31 denoting
the GHZ endpoints. Projection can bias fidelity. It is not a confidence bound.

The matched witness is P_Z + P_X(even) − 1 ≤ F in expectation, since the
endpoint and X-parity projectors commute and intersect at GHZ+. Sampling
can reverse the inequality. As a cross-check, linear F equals half the Z
endpoint frequency plus 1/32 times the sum of the 16 full X/Y parity
means with even Y count m and signs (−1)^(m/2). Thus only 17 settings
contribute directly to linear F. The other 226 recover the rest of ρ.
For independent shots on a stable state with trusted measurements, a
one-sided 95% Hoeffding penalty for linear F is
sqrt(log(20) × (0.5² + 16 × (2/32)²)/(2S)) ≈ 0.0214 at S=1024.
Require linear F minus this penalty > 0.5 for a separate GME claim.
Do not apply this rule to projected F or replace historical statistics.
Readout and rotation errors, drift and correlated shots can invalidate
ideal inference. The two estimates share data and are correlated.

## Planning only

Recommend S=1024 per setting to match historical per-basis sampling.
This gives 248,832 shots, 995,328 CZ applications and 1,244,160 measured
bits. Depth including measurement is 7 for 81 circuits and 8 for 162.
At S=512 use 124,416 shots with penalty 0.0302. The ten historical
2,048-shot execution intervals (0.860–0.888 s) extrapolate to roughly
102–105 s or 51–53 s respectively, excluding queues and variable batch
overheads. These are throughput estimates, not billing guarantees.
With effective capacity B settings per job, use ceil(243/B) jobs
(122 at B=2, 13 at B=20, one if B≥243). Only two per job is demonstrated
by the archived runs. Current limits and credits are unknown.

Before execution verify live calibration, couplings, provider PRX phase
convention, batch and shot limits, budget, final native prefixes and
wiring. Shuffle settings with a saved seed to reduce drift confounding.
Record job IDs, actual circuits, calibration and complete histograms.
Stop on changes or missing settings. The offline analysis checks count
shape and totals only, so verify provenance separately.

| Synthetic state (seed 5) | Exact F | Linear F | Projected F | Matched witness |
|---|---:|---:|---:|---:|
| GHZ+ | 1 | 1 | 0.97669 | 1 |
| 20% global white noise | 0.80625 | 0.80870 | 0.79888 | 0.72461 |
| Separable 00000 | 0.5 | 0.50159 | 0.48948 | 0.48535 |

These are single synthetic draws, not a hardware noise forecast.
The separable case illustrates why a point estimate alone is insufficient.
