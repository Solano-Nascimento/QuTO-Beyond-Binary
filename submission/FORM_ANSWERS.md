# Beyond Binary | Form answers for team review

These drafts follow the [organizer's published prompts](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement). Check the live form for field limits, additional questions and access requirements before submitting. The links below point to the public `feature/ghz` branch.

| Field | Submission link |
|---|---|
| Code | [Project](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz) |
| Part 1 | [Notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/notebooks/part1_lagrange.ipynb) · [CSV](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/submission/PART_1.csv) |
| Part 2 | [Notebook](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/notebooks/part2_resonance.ipynb) · [CSV](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/blob/feature/ghz/submission/PART_2.csv) |

## Part 1 · What did we demonstrate?

On LAGRANGE we obtained raw five-qubit scores of 0.72861 for GHZ and 0.58359 for a linear cluster. Both exceed the 0.5 biseparable threshold, with individual pooled lower limits of 0.70177 and 0.57150. Each series includes a pilot and nine follow-ups. The pilot decision rules were not fully archived. GHZ uses the star center directly. For the cluster we moved the logical center during preparation, implemented the path with six native CZ gates and restored logical bit order at measurement. A separate ten-job GHZ-5 tomography series excluded the exploratory pilot. Its mean linear fidelity was 0.794298, sample SD 0.005147 and pooled lower bound 0.784736. The matched two-setting witness averaged 0.740039.

Ten dedicated Mermin jobs gave 12.10625 ± 0.14267 (sample SD). The pooled 95% lower limit of 11.96942 exceeds the quantum biseparable threshold 8√2 under local measurements. Six adjusted context checks flag QB5. Locality is questionable on this shared device. We report the numerical violation without claiming unrestricted device independence, genuine multipartite nonlocality or a loophole-free Bell test.

A separate ten-job comparison delayed the QB4 analyser by 60 ns. The signed QB5 context contrast fell 55.42% and Holm flags fell from two to zero among 2,880 tests per arm. The optimized raw Mermin mean was 11.875, sample SD 0.147739, margin 3.799207 and pooled lower limit 11.738167. The targeted residual contrast remained positive. These data support a timing adjustment under the tested calibration. They cannot establish locality.

The two state families and matched tomography row support Level 4. We submit the Mermin rows for Level 5 review under the local-measurement premise. The assignment model accounted for 80.74% of the GHZ witness deficit under a transfer assumption. The matched idle and CZ contrasts were inconclusive. The dominant causal error remains unresolved and no readout correction enters the table.

## Part 2 · Criterion 1 · Why does the experiment certify entanglement?

For GHZ and connected graph states the largest squared Schmidt coefficient across every nontrivial cut is at most 1/2. Convexity therefore caps biseparable fidelity at 1/2. We bound cluster fidelity using two commuting color projectors. Their intersection is the target state, so the sum of their pass probabilities minus one lower-bounds fidelity. Each shot must pass every check of its color. On Emerald, ten new Cluster-20 jobs gave 0.54641 ± 0.01397 (sample SD), with a pooled one-sided 95% lower limit of 0.53786. All 81,920 shots were retained.

For GHZ-10 we combine endpoint population and X parity. For GHZ-13 and GHZ-14 we isolate endpoint coherence by averaging signed equatorial parities over n angles. The full modular filter cancels unwanted coherences. GHZ-14 reached 0.56876 with a pooled lower limit of 0.56235. These are trusted-device conclusions assuming comparable preparations across settings and independent shots for the sampling bounds. The limits are per series and do not cover systematic measurement error.

For Cluster-15 and Cluster-21 the half-credit witness adds ½ for two failed generators with disjoint supports within a color. The biseparable bound remains 0.5. This is a GME score with pooled lower limits of 0.518218 and 0.512957 respectively. Cluster-14 lacks a complete raw archive and is excluded.

## Part 2 · Criterion 2 · Which hardware adjustments matter?

We matched the graph to the processor. On Emerald, a calibration-weighted path search balances readout and gate errors. Alternating even and odd edges schedules 19 CZ gates in two disjoint layers with no SWAPs. Both measurement circuits have depth five. We checked the shared preparation fingerprint and logical readout wiring, then excluded the exploratory pilot from confirmation. On Garnet we used branching GHZ trees and fixed layouts across settings. Modular GHZ repetitions combine two jobs per repetition. GHZ-14 has consistent manifests but lacks archived per-job calibration responses.

We also tested the limitations of our optimization. A 22-site path selected for better predicted readout increased summed CZ infidelity from 0.0505 to 0.0697. Its simulated advantage reversed as gate noise increased. Archived assignment rates produced implausible local inverse estimates. We therefore report only raw hardware rows.

Cluster-15 on Garnet and Cluster-21 on Emerald used connected paths with two parallel CZ layers, depth five and no extra routing CZs. The next ten-job series at 16 and 22 sites had pooled lower limits of 0.481597 and 0.496782. We retained all runs. The Emerald QB8 screen was excluded from the fresh 22-site test.

## Part 2 · Criteria 3 and 4 · Scale and flexibility

Proposed weighting for team approval is 30% for scale and 10% for flexibility. Our largest target in the official CSV is Cluster-21. Its half-credit GME witness gave 0.52151 ± 0.01368 across ten fresh Emerald jobs, with pooled 95% lower limit 0.51296. The secondary two-color test failed. We also confirmed GHZ at 10, 13 and 14 qubits. The two families demonstrate different entanglement structures. On a fixed ten-qubit Garnet register, four GHZ basis targets passed simultaneous 95% GME bounds (0.518962, 0.517888, 0.544450, 0.543962) across ten matched jobs. Their ideal Gram matrix is identity. Noisy-state orthogonality was not measured.

The LAGRANGE diagnostic used ten randomized blocks. The measured SPAM model predicts a witness loss of 0.2252 against an observed deficit of 0.2789. The 120 ns idle and matched CZ-pair contrasts both include zero at the adjusted level. A dominant cause remains unresolved.

## Bonus · Scaling and limiting errors

The linear cluster requires n−1 CZ gates, two entangling layers on a suitable path and two measurement settings. Each shot takes linear time to check. This makes circuit construction and analysis scalable, while the probability of passing all checks can fall with size. The full GHZ filter uses n+1 settings. We have no hardware evidence at hundreds of qubits.

The 22- and 24-site pilots shared 19 physical checks. Of the difference of 144 rejected counts, 133 came from shots passing all shared checks and failing elsewhere. This points to specific neighborhoods for controlled experiments. A single joint pilot cannot isolate a dominant causal error. We propose interleaved reference patterns and matched-layout comparisons before attributing the loss to readout or gate errors.
