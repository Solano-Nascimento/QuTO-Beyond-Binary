# Linear cluster | Offline study and Emerald pilots

**13 December update.** [Physical stabilizer diagnostics](CLUSTER_DIAGNOSTICS.md) and [asymmetric readout checks](CLUSTER_READOUT.md) cover the ten Cluster-20 jobs and the 22/24 pilots. Keep the archived raw results. The snapshot alone fails consistency checks and does not support a new certification.

See [team progress](../team/TEAM_PROGRESS.md) before planning new jobs. Coordinate future submissions with Bekzhan through the shared runner. The standalone pilot commands below document how the initial pilots were collected. Do not replay completed jobs.

## Archived hardware results

Emerald, calibration b578d9a8-71ee-43aa-84aa-603f88a4775f, 1,024 shots per setting. The two jobs contain three exploratory results. The 10- and 15-qubit rows share a single job. Each size has only one repetition. All six histograms were checked against the saved estimates. Scores use all shots and no mitigation.

| Qubits | CZ order | CZ / depth per circuit | Even pass | Odd pass | Score | Individual lower 95% |
|---:|---|---|---:|---:|---:|---:|
| [5](../../results/raw/cluster/c9f3026025444907be7bb9cc0342851e/) | Sequential | 4 / 7 | 967 | 983 | 0.90430 | 0.85021 |
| [10](../../results/raw/cluster_batches/7d2c156e5fe24c9d9246cc4f52027d00/) | Parallel | 9 / 5 | 902 | 870 | 0.73047 | 0.67638 |
| [15](../../results/raw/cluster_batches/7d2c156e5fe24c9d9246cc4f52027d00/) | Parallel | 14 / 5 | 837 | 801 | 0.61816 | 0.56408 |

Each folder contains the plan, job ID, raw histograms and estimate. These are exploratory lower bounds under the assumptions below. Cross-size differences do not isolate the effect of scheduling. The Emerald pilots do not fulfill the LAGRANGE requirement.

Work based on b837dc9. The original full stabilizer implementation remains in `src/cluster_witness.py`. The two-setting implementation is in `src/cluster_two.py`, path search and simulation in `src/cluster_emerald.py`, and the optional pilot in `src/cluster_pilot.py`. See `tests/test_cluster_two.py` for the comparison and safeguards.

## Reproduce locally

From the repository root in PowerShell, using the project Python 3.12 environment (Qiskit 2.1.2, Aer 0.17.2, iqm-client[qiskit] 37.1.1, NumPy and pytest). Supply the downloaded IQM quality metric set locally. Change the path for a newer export.

```powershell
$cal = "calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json"
.\.venv\Scripts\python.exe -m pytest -q -s tests/test_cluster_two.py
.\.venv\Scripts\python.exe -m src.cluster_emerald $cal --sizes 5 10 15 20
.\.venv\Scripts\python.exe -m src.cluster_pilot $cal --qubits 5
```

These commands need no account. The last prints the offline path only.

## Why two bases suffice

For each vertex i, the generator is X on i and Z on its neighbors. Measure X on even vertices and Z elsewhere, then reverse roles. A generator passes when the XOR of its vertex bit and neighbor bits is zero. Count a shot as passing a color only when **every** generator of that color passes. Include every shot in the denominator. Logical bit zero is the rightmost displayed bit.

The color projectors A and B commute. Their product projects onto the unique simultaneous +1 state, the linear cluster. Since (I-A)(I-B) is positive, fidelity is at least P(A)+P(B)-1. Every cut of a connected chain crosses an edge. Measuring all other vertices locally in Z leaves a Bell pair across the cut up to local corrections. Equivalently the graph-state Schmidt spectrum across the cut is flat with rank at least two. Thus biseparable fidelity cannot exceed 1/2. For five qubits the odd/even cut has rank four, unlike GHZ (rank two). The two families are inequivalent under local unitaries.

For independent shots on the same state and trusted measurements the one-sided 95% Hoeffding penalty is sqrt(log(20) (1/N_even + 1/N_odd)/2). Use the lower limit above 0.5 for a conservative single comparison. A negative score is possible. Systematic readout and basis errors require separate validation. The bound is per run, without multiple-testing adjustment.

| Exact five-qubit probabilities | 32-term fidelity | Two-setting score |
|---|---:|---:|
| Ideal cluster | 1 | 1 |
| 80% cluster + 20% maximally mixed | 0.80625 | 0.675 |
| All zeros | 0.03125 | -0.625 |
| Random mixed, seed 13 | 0.038295 | -0.596535 |

## Emerald snapshot simulation

Quality set 2d9dbfad-ef10-4a46-977e-aed594864b91 describes calibration b578d9a8-71ee-43aa-84aa-603f88a4775f. The user identified this device as Emerald. A width-512 beam searches simple paths with observed CZ edges. Cost adds average unsuffixed assignment error and 1.5 times PRX infidelity per vertex plus CZ infidelity per edge. This heuristic may miss the optimum. The five-qubit choice is QB24, QB25, QB17, QB9, QB8.

Aer stabilizer simulation uses independent asymmetric readout after rotation. Model each H as one PRX error proxy. Convert average gate infidelity r to depolarizing strength d*r/(d-1) for dimension d=2 or 4. No explicit idle decay, gate timing, drift, crosstalk, leakage or correlated assignment model. Logical CZ count n-1. Ten repetitions with 1,024 shots per basis and NumPy SeedSequence([42,n]) child seeds.

| n | Mean score | Sample SD | Runs with lower95 > 0.5 |
|---|---:|---:|---:|
| 5 | 0.87490 | 0.00986 | 10/10 |
| 10 | 0.73135 | 0.01346 | 10/10 |
| 15 | 0.60010 | 0.01675 | 10/10 |
| 20 | 0.48516 | 0.01750 | 0/10 |

These are synthetic scenarios, with zero credits used. Each size uses a separately selected layout. Native compilation tests use a fake IQM device. The snapshot is a local input. Obtain the IQM export separately to repeat the noise study. The archived hardware histograms can be analyzed without it.

## Live preflight only

Run in an interactive terminal. Paste the token only at the hidden prompt. Never put it in a notebook, command line, chat or Git. See the [IQM adapter guide](https://docs.iqm.tech/iqm-client/user_guide_qiskit.html).

```powershell
.\.venv\Scripts\python.exe -m src.cluster_pilot $cal --qubits 5 --shots 1024 --live
```

This requests metadata, pins the calibration and checks path, classical wiring, common preparation hash, gate count and depth. No job is submitted. If the calibration ID differs, download the matching Emerald quality set and rerun the simulations and preflight. Check available access, current pricing and estimated charge in Resonance. The script does not check balances or enforce a credit cap.

## Parallel preparation and paired pilots

The optional --parallel flag applies even edges first, then odd edges. All CZ gates commute, so this preserves the state and n-1 gates while reducing entangling depth to two layers. One projective product basis cannot certify entanglement: a separable mixture diagonal in that basis reproduces any histogram. Two settings suffice here. Batching saves submissions, not measurement settings.

On IQMFakeAphrodite using the snapshot paths, total compiled depths changed from 12 to 5 at n=10 and 17 to 5 at n=15. These are compiler metrics, not live durations. The simulation table above used sequential preparation.

For a metadata-only check of two sizes, use:

~~~powershell
.\.venv\Scripts\python.exe -m src.cluster_pilot $cal --qubits 10 15 --parallel --shots 1024 --live
~~~

With explicit approval, adding --submit-one requests one job, four circuits and 4,096 total shots. Each size contributes a consecutive even-X, odd-X pair in argument order. Results go to results/raw/cluster_batches/<unique-id> with one shared job ID. This is one exploratory repetition per size. The two lower limits have individual 95% coverage, not simultaneous coverage. Check the provider dashboard for actual charges and job status before any retry.

## Paid pilot only after explicit authorization

Append `--submit-one` to the live command and confirm by typing `SUBMIT EMERALD`. This requests one job containing both circuits (2,048 total shots at the defaults). One job is exploratory. Under `results/raw/cluster/<unique-id>/`, review plan.json, job.json, raw.json and estimate.json. On failure check failure.json and the dashboard before retrying. Never assume a timeout means a job was free. Keep raw counts unchanged. Confirm the calibration IDs against the plan.

For Part 1 arrange separate LAGRANGE access. Its five-node star cannot directly host a five-node path. This Emerald pilot deliberately forbids routing. Design and test a separate routed preparation before seeking approval for LAGRANGE. Plan at least ten independent runs per submitted state after freezing the protocol.
