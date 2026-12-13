# Cluster scaling | Offline pilot brief

Historical offline plan at b03482f, based on archives through 15 qubits. The 17 and 20 pilots have since run. See [team progress](../team/TEAM_PROGRESS.md) for hardware results before scheduling any further work. The simulation commands require a local calibration snapshot.

## Runner v2 handoff

The offline compiler uses IQMFakeAphrodite and paths from Emerald snapshot b578d9a8-71ee-43aa-84aa-603f88a4775f. Regenerate manifests with the command below. Each target has its own layout, so prepare them separately in runner_v2. Use 4,096 shots per setting, one exploratory repetition per size, 16,384 shots total. Prioritize 17 first. No cost estimate is implied.

| Size | CZ per circuit | Extra routing CZ | Depth | Shared prefix hash within pair |
|---|---:|---:|---:|---|
| 17 | 16 | 0 | 5 | 0f3f92fc8c7d1e3f |
| 20 | 19 | 0 | 5 | dadf7bbf44790c91 |

Never submit the fake-backend manifests. On the live target recheck calibration, connected path, native gates, common prefix, physical-to-classical map and cost. Rebuild if calibration changes. Save counts and IDs before analysis. Order each pair even-X then odd-X. Apply src.cluster_two.estimate to the two raw histograms. Do not combine independent sizes into one score.

## Matched shot simulations

Three independent simulated repetitions per configuration, 8,192 shots each. The two-setting row estimates the joint-projector lower bound. Other rows estimate a mean signed stabilizer expectation. Their population targets differ. All use the same parallel preparation and calibrated noise proxy per size. See [model assumptions](README_CLUSTER.md).

| Qubits | Circuits | Shots each | Mean score | Mean of individual lower limits | Limits above .5 |
|---:|---:|---:|---:|---:|---:|
| 17 | 2 | 4096 | 0.55168 | 0.52463 | 3/3 |
| 17 | 16 | 512 | 0.67716 | 0.06523 | 0/3 |
| 17 | 32 | 256 | 0.67879 | 0.24609 | 0/3 |
| 17 | 64 | 128 | 0.68791 | 0.38194 | 0/3 |
| 17 | 128 | 64 | 0.67676 | 0.46041 | 0/3 |
| 17 | 256 | 32 | 0.67635 | 0.52337 | 3/3 |
| 17 | 512 | 16 | 0.68197 | 0.57379 | 3/3 |
| 20 | 2 | 4096 | 0.48324 | 0.45619 | 0/3 |
| 20 | 16 | 512 | 0.63599 | 0.02405 | 0/3 |
| 20 | 32 | 256 | 0.64307 | 0.21036 | 0/3 |
| 20 | 64 | 128 | 0.63208 | 0.32611 | 0/3 |
| 20 | 128 | 64 | 0.63159 | 0.41524 | 0/3 |
| 20 | 256 | 32 | 0.63241 | 0.47942 | 0/3 |
| 20 | 512 | 16 | 0.63924 | 0.53107 | 3/3 |

For each uniform generator mask x, the Z support is the path adjacency matrix times x modulo two. Commuting the Z factors through selected X factors contributes one minus sign per selected edge. Converting XZ to Y adds a sign for every pair of Y positions. The stabilizer group average is the target projector. Sampling masks independently with replacement therefore estimates target fidelity under trusted measurements. Preserve signs, duplicate masks, identity draws and all shots.

For K independent draws the per-draw signed mean lies in [-1,1]. Subtract sqrt(2 ln(20)/K) for a one-sided 95% Hoeffding limit. Shots within one draw share the same mask. The two-setting rows use their own shot-level bound. The limits concern the sampled statistic, and do not correct measurement bias. These are exploratory per-configuration limits, without multiplicity adjustment. Three repetitions cannot establish a reliable success probability. Higher circuit counts may increase latency and price even when shots match. No random-setting hardware runs are planned until these issues are reviewed.

## Reproduce from the repository root

~~~powershell
$cal = "calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json"
.\.venv\Scripts\python.exe -m src.cluster_preflight $cal
.\.venv\Scripts\python.exe -m src.cluster_random $cal --runs 3
.\.venv\Scripts\python.exe -m pytest -q tests
~~~

Both experiment commands are offline only. Manifests under results/simulated/cluster/preflight are local compilation records.
