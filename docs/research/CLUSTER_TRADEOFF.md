# Cluster-20 | Scheduling and redundant readout

Keep the target and layout fixed. The archived path has 19 nearest-neighbor CZ gates. Adjacent edges share a vertex, so they require at least two CZ layers under the direct pairwise preparation. Coloring edges by parity achieves that minimum. This does not imply minimum hardware error. The original compiled two-setting pilot had depth 5 including local gates and readout. Compiler depth counts layers, not elapsed time.

## Sensitivity study

Run from the project root:

~~~powershell
.\.venv\Scripts\python.exe -m src.cluster_tradeoff calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json
~~~

Simulated only. Each row uses 32,768 samples per color, seed 42, shared random numbers where applicable. Standard errors are about 0.003 to 0.004 per score and exclude model error. This is a scenario comparison, not a fit. The no-timing model scores 0.48355, versus the real pilot 0.55273. Compare deltas within this model, not absolute predictions for Emerald.

The sampler propagates Pauli faults through Clifford CZ gates. Conditioned on a color setting the ideal Z bits are uniform and the X bits follow from the adjacent Z parities. It applies the snapshot's asymmetric readout rates, PRX and CZ depolarizing proxies as in the Aer study. For each idle CZ slot it applies a phase flip with probability (1-exp(-t/T2))/2. A hypothetical simultaneous-gate event flips both facing boundary phases when the left endpoints of two concurrent edges differ by two. The three-layer schedule eliminates this particular event by construction. Other interference can remain.

| CZ layers | Idle slot assumption | Boundary event probability | Score |
|---:|---:|---:|---:|
| 2 | 40 ns | 0 | 0.47845 |
| 3 | 40 ns | 0 | 0.45795 |
| 19 | 40 ns | 0 | 0.23596 |
| 2 | 40 ns | 0.005 | 0.36426 |
| 3 | 40 ns | 0.005 | 0.45795 |

The slot times and boundary probability are assumptions, not measured Emerald parameters. For a live comparison verify native schedules are actually distinct. Commuting gates can be reordered by the compiler. Hold the state, qubits, bases and shots fixed, interleave both schedules and compare paired differences.

## Three-vote readout

After basis rotation, copy selected classical-basis values to two fresh neighbors using two H-CZ-H target sequences. Apply majority voting to all shots. The model includes assignment errors, target rotations, CZ faults and a simple post-rotation 1-to-0 decay model using snapshot T1. Unprotected data wait two slots, the first copy waits one. No explicit ancilla initialization error, leakage, correlated assignment or partial readout scheduling. Do not treat these scores as hardware GME certificates. Validate the effective joint measurements before making such claims.

| Protected data sites | Total physical qubits | CZ count | Zero slot time | 80 ns per copy | 200 ns per copy |
|---:|---:|---:|---:|---:|---:|
| 0 | 20 | 19 | 0.47845 | 0.47845 | 0.47845 |
| 2 | 24 | 23 | 0.52350 | 0.47443 | 0.40405 |
| 4 | 28 | 27 | 0.55386 | 0.50677 | 0.44040 |
| 8 | 36 | 35 | 0.51602 | 0.47916 | 0.41998 |

Four protected sites in this heuristic ordering are QB20, QB10, QB53 and QB37. This is the best of the sampled protection levels at 80 ns, not a global optimum. At 200 ns the unprotected baseline wins. Extra readout bits help only through their decoder. Ancillas never count toward the target cluster size.

## Frozen confirmation

[Emerald hardware summary](../../results/raw/cluster_confirmation/emerald20_v1/summary.json). Ten distinct new job IDs, 81,920 shots, unchanged calibration and preparation across all ten stored plans. The score is a fidelity lower-bound estimate. Mean 0.54641113, sample SD 0.01397109, challenge margin 3.32194, pooled one-sided 95% limit 0.53785906. Nine individual lower limits exceed 0.5. Run 02 has score 0.52539 and individual lower limit 0.49835. It remains in the series. No simultaneous claim for all ten jobs. No mitigation or postselection. This is Resonance evidence only.

The separate src.cluster_confirm command uses ten fresh jobs with 4,096 shots per color and no ancillas. The pilot is excluded. It checks the original calibration, preparation hash and layout, preserves job IDs and stops on incomplete records. Review the dashboard before resuming after interruptions. The pooled Hoeffding limit assumes independent shots and trusted measurements with comparable preparation across bases. Between-job sample SD is used for the competition margin. Keep subsequent exploratory changes outside the confirmation series.
