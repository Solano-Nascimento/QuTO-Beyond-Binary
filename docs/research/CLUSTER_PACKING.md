# Two-setting GME test for linear clusters

**13 Dec 2026 | [Final data and decision rule](../../submission/final_review/README.md)** Emerald Cluster-22 confirmed with 960 fresh random stabilizer draws across ten jobs. Mean 0.620573, pointwise lower 0.541572. Eight Garnet targets and both Emerald grids confirmed. All acquisitions complete. Older queue instructions below are historical.


We use the same two global measurements as the [two-color witness](../../src/cluster_two.py). The new score retains information about **which** stabilizers fail. It can certify genuine multipartite entanglement (GME) under trusted measurements. It does **not** lower-bound fidelity. The biseparable threshold is $1/2$.

## What to compute

For each path site $i$ define $K_i = X_i\prod_{j\sim i} Z_j$. Measure X on the even sites and Z on the odd sites, then interchange X and Z on a fresh preparation. Each shot gives all stabilizer signs for one color. An odd bit sum on a center and its existing neighbors means a failed check. Logical site 0 is the rightmost bit.

For a shot, let $k$ be the maximum number of failed checks whose supports are pairwise disjoint. A greedy left-to-right scan works because their supports are ordered intervals. For the primary score it suffices to check whether the outermost failed centers are at least three indices apart. Same-color distances on a path are even.

| Failed checks in one setting | Two-color | Pilot packing | Half credit |
|---|---:|---:|---:|
| None | 1 | 1 | 1 |
| One, or two with a common neighbor | 0 | 0 | 0 |
| Two or more disjoint supports among the failures | 0 | $(2^{k-1}-1)/(2^k-1)$ | 1/2 |

Sum the two mean payoffs and subtract 1. Keep **every** shot. No inference about the cause of an error or inversion of a readout model enters the calculation. The half-credit score $S$ dominates the pilot packing score, which dominates the two-color score. The latter is a lower bound on target fidelity by the union bound on the commuting projectors.

For example, applying Z at sites 0 and 4 of an ideal five-site cluster gives a graph-basis vector orthogonal to the target. Its half-credit score is 0.5. This illustrates why converting the new score to fidelity would be incorrect.

## Biseparable bound

Write $P_E(s)$ and $P_O(s)$ for the probabilities of observing the exact failure strings $s$ on the two colors. Call a nonempty string *simple* if all its failed checks have a common site, or equivalently $k=1$ on a path. Then

$$
2S=P_E(0)-P_E(\mathrm{simple})+P_O(0)-P_O(\mathrm{simple}).
$$

Fix any nontrivial bipartition $A|B$ of the qubits. Over $\mathbb F_2$, form the even-by-odd matrix $C$ of graph edges crossing this cut. The path is connected. Pick $C_{ij}=1$ and set $a=C e_j$, $b=C^T e_i$. Both strings are simple, since all the indicated centers have the same neighbor. Thus

$$
2S\le [P_E(0)-P_E(a)] + [P_O(0)-P_O(b)].
$$

For a binary string $x$ on the even sites, write $K_E(x)=\prod_{i\in E} K_i^{x_i}$, and define $K_O(y)$ similarly. The first bracket equals the uniform average of $\langle K_E(x)\rangle$ on $a^T x=1$. Indeed the corresponding mean of $(-1)^{x^Ts}$ is 1 at $s=0$, −1 at $s=a$, and zero otherwise. The second bracket uses $b^T y=1$.

**Pairing the two averages.** The following coupling has exactly these uniform marginals and $x^T C y=1$ in every pair. Factor $C+ab^T=UV^T$ over $\mathbb F_2$, with both factors of full column rank $d$. Row $i$ and column $j$ of this remainder vanish, so row $i$ of $U$ and row $j$ of $V$ vanish. Since $a_i=b_j=1$, the columns of $[a,U]$ are independent, as are those of $[b,V]$. Draw $t$ uniformly from $d$ bits. Sample uniformly on the two affine sets

$$
a^T x=1,\quad U^T x=t,\qquad
b^T y=1,\quad V^T y=\mathbf 1+t.
$$

Full rank gives equal nonzero fiber sizes, including the rank-zero case. Consequently each marginal is uniform on the desired hyperplane and $x^T C y=1+t^T(\mathbf 1+t)=1$.

**Local anticommutation.** On side A, each selected even–odd edge internal to A contributes two local X/Z anticommutations. Each selected crossing edge contributes one. The total parity is $x^T C y=1$. The same holds on B. Hence on either side the two restricted Pauli products anticommute. Their expectation vector has Euclidean norm at most one, as seen by squaring any real linear combination of the two Pauli products. For a state product across this cut, Cauchy–Schwarz bounds the sum of the two global expectations by one. Averaging the coupled pairs gives $2S\le 1$. The bound extends by linearity to mixtures across all cuts. The choice of crossing edge is only for the proof, with no cut chosen during analysis.

Z dephasing of a single endpoint of the ideal cluster produces a separable mixture across that cut and attains $S=1/2$. Pointwise domination gives the same tight threshold for pilot packing. The [offline tests](../../tests/test_cluster_packing.py) also find a perfect matching of the two uniform distributions using the anticommutation constraint for every bipartition through 10 sites, padding a shorter color with a dummy bit.

## Generalization to other graph states

The linear packing proof is not claimed for arbitrary graphs. The repository now includes a separate implementation in `src/graph_state.py`:

- graph preparation and stabilizer generators for arbitrary undirected simple graphs;
- bipartitioning for graph states with two local measurement settings;
- two-color fidelity lower-bound evaluation;
- random stabilizer settings and signed expectations for arbitrary graph states.

For a connected bipartite graph, the even and odd stabilizer sets give two commuting projectors whose product is the graph-state projector. The standard two-color bound is still

$$
S=P_E+P_O-1,
$$

and $S>1/2$ remains a conditional GME witness under trusted measurements and a common preparation. It does not estimate fidelity or inherit the linear-path half-credit gain.

The star graph is included as a small GHZ-class test. The ideal state passes both the path and star graph-state tests. Random stabilizer draws include repeated masks and the identity, preserve signs and compare each sampled Pauli expectation directly.

The packing half-credit rule is **not** automatically valid on trees or loops. It needs a new proof based on the failed stabilizer supports and cut structure. Hardware optimization for one graph family must be frozen separately for another graph family; no claim of universal scaling should follow from Cluster-15 alone.

## Flexibility, orthogonal states and scoring

GHZ and linear cluster states are different quantum-state families. The statement that GHZ and cluster states are orthogonal is not generally meaningful without specifying the register size and the exact basis states. For example, GHZ variants can be made mutually orthogonal by changing computational amplitudes or signs, while the GHZ and cluster states on the same Hilbert space can overlap as ordinary state vectors.

For flexibility scoring, a valid experiment can demonstrate more than one well-defined state family or several mutually orthogonal targets within a family. It does not earn a flexibility claim merely by changing the witness threshold or path layout.

The next offline and hardware protocol should therefore:

- state whether each target is unique, distinguishable and mutually orthogonal to the others;
- identify the Hilbert-space dimension and exact preparation circuit;
- preserve one common witness if the method generalizes, or freeze separate witnesses;
- run a control and candidate in matched calibration blocks;
- avoid counting pilots and confirmation runs twice;
- report per-target lower bounds and a multiplicity rule chosen before acquisition.

The graph-state implementation is useful for this plan because star, path and more general bipartite graphs can share stabilizer construction and random-stabilizer sampling. The half-credit construction itself remains linear-path-specific until its proof is generalized.

The standard two-setting graph-state construction is described by [Tóth and Gühne](https://www.gtoth.eu/Publications/PRL05.pdf). Related graph-state witness improvements using separated neighborhoods appear in [Jungnitsch, Moroder and Gühne](https://arxiv.org/abs/1106.1114). The argument above is self-contained. We make no priority claim.

## Statistical interpretation

For $N_E,N_O$ independent shots and payoffs in $[0,1]$, subtract $\sqrt{(\ln 20)(1/N_E+1/N_O)/2}$ for a one-sided 95% Hoeffding lower limit. Compare strictly against 0.5. The penalty is 0.02704404 per job and 0.00855208 pooled across ten equal jobs. The sample SD describes between-job scatter. The challenge margin is the mean minus 0.5 divided by the sample SD.

This tests a common prepared state, or an equal mixture of the per-job states if the two bases in each job sample the same state. It assumes trusted Pauli measurements and independent shots. Basis-dependent preparation, correlated readout, drift between settings or shot correlations could invalidate the interpretation. Identical preparation instructions help check this assumption but cannot prove it. These are conditional GME statements. No device-independent result follows.

## Emerald measurements and simulation

The [20/21 pilot](../../results/raw/cluster_batches/emerald20_21_v1) reversed the archived Cluster-20 path and appended QB16 at QB24. The 19 common stabilizers retain their physical supports. The total rejections across both settings rose from 1,847 to 1,989. Of these, 1,801 and 1,863 involved at least one common check. The remaining 46 and 126 involved only changed supports. Neither difference identifies a causal noise source.

| Pilot | Two-color | Pilot packing | Half credit (retrospective) |
|---|---:|---:|---:|
| 20 | 0.549072 | 0.562302 | 0.568604 |
| 21 | 0.514404 | 0.531122 | 0.539063 |

At 21 sites the two measurements had 102 and 100 outcomes with disjoint failures, giving a gain of 202 / 8,192 in the half-credit score. The pilot met the original screening criteria (20-site lower limit above 0.5 and 21-site two-color score above 0.5085521). The ten-job [confirmation plan](../../results/raw/cluster_confirmation/emerald21_v1/plan.json) excluded the pilot, fixed half credit as primary and two-color as secondary before acquisition, and retained pilot packing for descriptive comparison. Test the secondary only if the primary passes. Intervals are pointwise.

On the older 22-site path, retrospective half-credit lower limits for the joint pilot, witness-only run and readout batch were 0.477106, 0.476252 and 0.435725. The 24-site pilot gives 0.451838. None clears the threshold.

### Offline comparison

Use `python -m src.cluster_packing_study` with the local quality export. The [simulation table](../../results/simulated/cluster_diagnostics/emerald_packing.csv) contains ten paired seeds per configuration, 4,096 shots per basis. The last column adds an X error only at the new tip before preparation, at the dashboard initialization rate. This sensitivity check can double count assignment effects. It is not a correction applied to hardware data.

| Path | Two-color mean | Half-credit mean | Half-credit with extra X |
|---|---:|---:|---:|
| 20 | 0.48030 | 0.51074 | — |
| 21 via QB16 | 0.44548 | 0.47906 | 0.48257 |
| 21 via QB54 | 0.44795 | 0.48202 | 0.46687 |
| 22 via QB16, QB8 | 0.42239 | 0.46050 | 0.45757 |
| 22 via QB16, QB15 | 0.41982 | 0.45841 | 0.45774 |

At 22 the differences are small. Prefer QB15 as a first pilot because it has the smaller added CZ error (0.294% vs 0.425%) and initialization estimate (0.079% vs 0.533%). QB8 has lower assignment error. Both extensions keep 20 of the 21 physical stabilizer supports. No simulated 22-site mean passes 0.5, and model bias at 20 is substantial. The choice is exploratory.

### Manual next pilot

From the repository root in PowerShell, with the project environment active, run the usual [cluster pilot](../../src/cluster_pilot.py). The example uses one 22-site pair, 8,192 shots. The last line is the only one that requests a paid job. Inspect the printed plan, then enter `SUBMIT EMERALD` only if you intend to run it.

```powershell
$snapshot = "calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json"
python -m src.cluster_pilot $snapshot --qubits 22 --parallel --shots 4096 --extend-21 QB15
python -m src.cluster_pilot $snapshot --qubits 22 --parallel --shots 4096 --extend-21 QB15 --live --submit-one
```

For live verification alone omit `--submit-one`. Preserve the returned directory. It contains the usual two-color estimate and a separate `half_credit.json`. Check the 22-site half-credit lower limit against 0.5. If planning a fresh ten-job confirmation, the projected minimum mean is 0.5085521. A pilot only screens the candidate and stays outside any fresh series.

### Emerald 21 replacement confirmation (partial)

[Replacement plan](../../results/raw/cluster_confirmation/emerald21_v1_replacement_20261213/plan.json) · [run 01](../../results/raw/cluster_confirmation/emerald21_v1_replacement_20261213/run_01/raw.json)

Job `01a26ded-61df-7208-bf7d-1ad2291de150` returned 4,096 shots per color on calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`. The two settings had 3,043 and 3,054 perfect outcomes and 227 additional outcomes with disjoint failures in total. Half credit gives (6097 + 227/2)/4096 − 1 = 0.5162353515625, with a one-sided 95% lower limit of 0.4891913143. Two-color gives 0.488525390625 with lower limit 0.4614813534. Neither individually passes.

Run the following offline from the repository root. Adding only `--live` requests a hidden token and validates the current calibration and native payload without submitting.

```sh
python -m src.cluster_scale_series --series-dir results/raw/cluster_confirmation/emerald21_v1_replacement_20261213
```

The two fixed depth-5 circuits each use 20 CZ and zero swaps. The preparation SHA-256 is `da3b72fccd49e665b8ee65a3b46f2d8d2173180ac7129b64143d96deeb54300a`. Nine sequential jobs remain (73,728 shots). Verify operator handoff, replacement rationale, pending jobs, device limits, account and cost before requesting spending approval. The old archive contains a sixth ID without a local result. Its status cannot be inferred. Exclude all original jobs and the screening pilot. An outcome-dependent restart would compromise confirmatory interpretation.

Keep all ten replacement runs. Test the half-credit mean minus sqrt(ln(20)/(4096 × 10)) strictly above 0.5, then test two-color under the same rule. Report sample SD, (mean − 0.5)/SD when defined, and individual lower-limit passes. No submission row at this stage. On interruption inspect the saved intent and provider history. Use collection only for known IDs. Never retry an uncertain dispatch.

### Fresh Emerald Cluster-21 confirmation on c4624b70

The old calibration expired. Both earlier series stay separate, including the unresolved original job 06. Neither contributes observations to this new series. Their replacement rationale remains unknown. Preserve this history when interpreting any future confirmation.

[Live preflight manifest](../../results/processed/emerald21_v2_c4624b70.json) · [Native instructions](../../results/processed/emerald21_v2_c4624b70.native.json)

Two live checks agreed on the fixed 21-site path, 20 CZ edges, depth 5, no swaps and the two 21-bit measurement maps. The only instruction difference from the previous design was PRX angle rounding by 2⁻⁵² radians. The fresh hashes are pinned exactly. No extra screening pilot is planned. Calibration changes can still change physical performance.

Use the v2 notebook in a clean LAGRANGE kernel, then verify the saved protocol before any spending decision.

```python
from src import cluster21_fresh as f
assert f.preflight(emerald_v2) == f.read(f.MANIFEST)
```

Ten fresh independent jobs each contain both colors at 4,096 shots each. Retain all outcomes. Half-credit passes if the ten-job mean exceeds 0.5085520754767375. Test two-color second only after that pass. Report each score, sample SD, challenge margin, pooled lower limit and individual passes. No mitigation or outcome-based stopping.

Dashboard limits of 100 circuits, 20,000 shots per circuit and 2,000,000 total cover this 81,920-shot design. For planning only, the [earlier Emerald GHZ acquisition](../../results/raw/ghz/ghz20_emerald_modular_pilot_20261212T202812Z_104b3c03/summary.json) took 7.216939 QPU seconds for 8,192 shots across two jobs. Scaling by shots gives 72.17 seconds or 54.13 credits at 0.75 credits/s. Circuit, calibration, billing and job overhead differ. This is neither a quote nor an upper bound.

No dispatch from this preflight. Require verified account balance, project job history and exclusive handoff, a spending limit and explicit authorization. Before each job revalidate the calibration and exact fingerprints. Persist intent before dispatch and ID immediately afterward. Stop on ambiguity, duplicate, resource or metadata mismatch without retrying.

#### v2 dispatch and recovery

[Runner](../../src/cluster21_runner.py) is inert on import. The earlier series CLI does not dispatch v2. Use only one operator and one working copy. Verify the dashboard for completed and pending v2 jobs and obtain explicit authorization before dispatch. The runner requires the approval phrase, dashboard clearance and the reviewed completed count (zero initially). Do not use the historical calibration notebook.

The operator designated 80 credits as an alert and authorized the ten jobs within the available balance. Before each dispatch, estimated past spend plus the remaining job count times the larger of 8 credits or the highest observed job estimate must fit the authorized balance. The first job thus has an 8-credit planning allowance. Timing comes from execution start and end events. Missing or inconsistent timing blocks continuation. Execution time may differ from billable time. A local projection cannot enforce a hard provider debit cap or stop an in-flight job. Require a provider limit if an absolute ceiling is necessary.

Use these non-dispatch operations from the repository root.

```python
from src import cluster21_runner as runner
state = runner.audit()  # offline
# Only for interrupted collection with an archived provider ID:
# state = runner.audit(recover_backend=emerald_v2)
```

Inspect the archive and dashboard again before explicitly resuming at the exact completed count. An intent without ID or a corrupt record requires manual reconciliation. Never remove an intent to repeat a dispatch. Retain every completed result regardless of score. Final statistics are available from the offline audit even if interrupted before the summary write.

### Completed v2 series

[Raw records and statistics](../../results/raw/cluster_confirmation/emerald21_v2_c4624b70) · [Part 2 report](../../submission/PART_2_RESONANCE.md)

Ten unique jobs returned 81,920 shots. After job 01 a stale notebook import interrupted analysis. Reloading the module recovered the already saved result and dispatch continued at 02. No job was retried. The primary pooled bound passed (0.51295671, 2/10 individual passes). The secondary bound failed (0.48397722, 0/10). Execution timelines total 34.010195 seconds, about 25.51 credits at the reported rate. Actual invoice unavailable.

### Matched Cluster-22 screening on Emerald c4624b70

[Plan](../../results/processed/cluster22_matched_c4624b70/plan.json) · [Native circuits](../../results/processed/cluster22_matched_c4624b70/native.json)

One job contains the confirmed 21-site control, its QB15 extension and its QB8 extension, in that order. Each pair uses 4,096 shots per color. The previous unsuccessful 22-site path is excluded. Both extensions use 21 CZ in two layers at depth five without routing. Assignment errors are for constant readout. Initialization values are model estimates, with no heralding or mitigation in the acquisition.

| Added tip | CZ error from QB16 | Initialization error | Assignment error |
|---|---:|---:|---:|
| QB15 | 2.0258% | 0.6051% | 1.36% |
| QB8 | 0.4743% | 0.6875% | 0.69% |

Before acquisition, require control half-credit score > 0.5 and candidate half-credit score > 0.5085520754767375. This projects the ten-job Hoeffding penalty and does not establish certification. Select the highest eligible score, breaking exact ties toward QB8 for its lower CZ and assignment errors. Two-color is secondary only. No pilot counts enter confirmation. A selected path still requires ten fresh independent jobs and a pooled lower limit above 0.5.

[Matched pilot archive](../../results/raw/cluster_batches/cluster22_matched_c4624b70) · [Unsubmitted confirmation plan](../../results/processed/cluster22_matched_c4624b70/confirmation.json)

Job `01a26e39-b399-750d-b30a-576791c92a12` returned all 24,576 shots on the frozen calibration. Execution took 12.835630 seconds (estimated 9.63 credits). The screening protocol was committed at f62326f before dispatch.

| Path | Half-credit | Lower 95% | Two-color | Lower 95% |
|---|---:|---:|---:|---:|
| 21 control | 0.512817 | 0.485773 | 0.484131 | 0.457087 |
| 22 via QB15 | 0.491699 | 0.464655 | 0.462891 | 0.435847 |
| 22 via QB8 | 0.520386 | 0.493342 | 0.490234 | 0.463190 |

QB8 passed screening. No individual bound exceeded 0.5. This comparison cannot attribute the difference to the added CZ alone. The selected score may reflect favorable sampling. The ten separate QB8 definitions from `src.cluster22_matched.confirmation()` require 81,920 new shots. Scaling the pilot by shots gives about 42.8 seconds or 32.09 credits before variation in job overhead. Require new authorization, current calibration and duplicate checks before execution.

### Fresh QB8 confirmation outcome

[Ten fresh acquisitions](../../results/raw/cluster_confirmation/emerald22_qb8_c4624b70) · [Per-run and pooled statistics](../../results/raw/cluster_confirmation/emerald22_qb8_c4624b70/summary.json)

The frozen QB8 series completed on Emerald calibration `c4624b70-b1e9-4087-b01e-8aee0dd59b8e`. All 10 distinct jobs used both settings at 4,096 shots each (81,920 shots). The matched pilot was excluded. No retries, mitigation, post-selection or outcome-based stopping occurred.

| Score | Mean | Sample SD | Margin | Pooled lower 95% | Individual passes |
|---|---:|---:|---:|---:|---:|
| Half-credit | 0.50533447 | 0.00909987 | 0.58621 | 0.49678240 | 0/10 |
| Two-color (descriptive) | 0.47531738 | 0.00988858 | −2.49607 | 0.46676531 | 0/10 |

The primary mean missed the required 0.50855208 by 0.00321760 after accounting for the frozen Hoeffding penalty. This series did not certify 22-party GME. The secondary test was gated on primary success. No official result was added. Cluster-21 remains the largest confirmed target.

The ten provider execution intervals sum to 35.010977 seconds. At 0.75 credits per second the implied debit is 26.26 credits. Run 01 reports just 0.048386 seconds despite two complete histograms. Treat the cost as approximate pending billing reconciliation. The original timing records are preserved.

Reproduce offline with `from src.cluster21_runner import audit` and `audit(qb8=True)["statistics"]`. The independent recount in `tests/test_cluster22_matched.py` checks both scores against the individual bit strings.
