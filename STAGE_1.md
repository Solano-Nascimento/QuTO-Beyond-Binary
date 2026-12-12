# Stage 1 | Modular GHZ witness, offline validation

Base 9d446b507eabc2fa0c696c814bb472f2bba7291f. Added `src/ghz_filter.py` (plan, fenced circuits, sparse estimator), `src/ghz_filter_study.py` (synthetic repetitions), `tests/test_ghz_filter.py` and this report. Existing GHZ and cluster modules, raw data and execution controls are unchanged. No hardware runner is included.

## Derivation and boundaries

For input bit string x in logical order, a tensor product of equatorial observables flips every bit with phase exp(i sum_i theta_i (1-2x_i)). Measuring after RZ(-theta) then H gives precisely cos(theta)X + sin(theta)Y. Set d=(-n) mod k, w=(1 repeated n-d times, 2 repeated d times), m=sum(w)/k, theta_i=pi j w_i/k. Multiplying by (-1)^(jm) cancels the global factor, leaving exp(-2 pi i j w.x/k). Equal weighting over j selects exactly the zero residues, including both endpoints. Complementation preserves this set.

Each additional complementary pair contributes at most twice the modulus of its coherence, bounded by the sum of its populations by positivity of the 2-by-2 principal minor. Subtract their total D once. Thus (P_Z+C_k-D)/2 <= true GHZ+ fidelity. Across each nontrivial cut the two equal Schmidt coefficients bound squared product overlap by 1/2. Convexity extends this to biseparable mixtures. A true lower bound above 1/2 suffices for genuine multipartite entanglement.

For k=1, C=2 P_X-1 and D=1-P_Z recover the historical score. For k=n only the endpoints survive, giving exact fidelity in expectation with trusted measurements. See [Gühne et al.](https://arxiv.org/abs/0706.2432) for the linear-setting reference. Intermediate weights are heuristic. Different residue sets need not be nested. Neither monotonic gain nor optimality follows.

## Estimation

Supply Z then E0 through E(k-1) as separate raw count dictionaries. Circuit metadata and returned settings identify the weights, basis, logical angles and sign. Keep them with the original histograms. The optional mapping gives the classical bit index of each logical qubit, rightmost bit zero. A common mapping is required. Permute each histogram first if mappings differ. The estimator traverses observed outcomes only and retains negative values.

A Z sample contributes +1/2 at endpoints, -1/2 on unwanted residues and 0 otherwise. Its plug-in variance is [P_Z+D-(P_Z-D)^2]/4. Each equatorial sample contributes signed parity divided by 2k. Divide each variance by its own shot count and sum before taking the square root. This includes the negative covariance of the disjoint Z indicators. The plug-in SE can vanish at boundaries.

For independent shots on one stable preparation with trusted axes, the sum of squared per-shot ranges is bounded by S = R_Z^2/N_Z + sum_j 1/(k^2 N_j), where R_Z=1 for k<n and 1/2 for k=n. Hoeffding gives the one-sided penalty sqrt(S ln(1/alpha)/2). Use alpha=.05 per comparison. No simultaneous guarantee or correction of systematic errors. The historical two-penalty implementation remains available. Do not attribute a change in confidence rule to the filter.

## Offline comparisons

Exact probability tests cover n=2 through 6, all k, GHZ signs and phase 0.73, classical mixture, product, split product, random pure and mixed inputs. Tolerance 1e-10. The three-qubit 60% GHZ+ and 40% antisymmetric 001/110 mixture yields 0.2, 0.6, 0.6 for k=1,2,3. For n=5 the k=4 weights are 11222 with positive signs, k=5 gives 11111 with alternating signs. For n=12, k=4 only Hamming weights 4 and 8 are deducted.

The fixed-budget test uses 60% GHZ+ and 40% antisymmetric 00011/11100 on five qubits. Qiskit density-matrix probabilities, NumPy seed 42, 1,000 independent multinomial repetitions per method, 2,048 shots each. No QPU jobs, time or credits. SD and margin below describe synthetic repetitions only.

| k | Z + equatorial shots | P_Z | C | D | Mean | SD | Margin | Penalty | Mean L | L <= true score | L > .5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1024 + 1024 | .59935 | .20008 | .40065 | .19939 | .02166 | -13.876 | .05409 | .14530 | 99.7% | 0% |
| 4 | 1024 + 4 x 256 | .60023 | .59833 | 0 | .59928 | .01332 | 7.456 | .05409 | .54519 | 100% | 100% |
| 5 | 1024 + 4 x 205 + 204 | .60024 | .59925 | 0 | .59974 | .01360 | 7.332 | .04276 | .55698 | 100% | 100% |

All three limits covered true fidelity 0.6 in all repetitions. The chosen contaminant is rejected by both larger filters. In expectation C increases by .4 and D falls by .4, each adding .2 to the score. The extra .01133 improvement in penalty for k=5 comes from the narrower Z range. This favorable example cannot predict gains on LAGRANGE. The archive lacks the extra equatorial measurements.

Separate offline compilation on IQMFakeAdonis with initial physical indices [2,0,1,3,4], seed 42, optimization level 1, yielded four CZ gates and depths 7 (Z) and 8 (equatorial) for all three plans of 2, 5 and 6 circuits. The ordered native preparation gates, parameters and wires matched within each plan before the barrier. Only single-qubit operations followed it. Native timing and actual cost remain unknown. The ideal Aer sampling test uses 512 shots per logical circuit. The independent fake compilation check cannot establish identical live pulses.

## Reproduction from project root

```powershell
.\.venv\Scripts\python.exe -m src.ghz_filter_study
.\.venv\Scripts\python.exe -m pytest -q -s tests/test_ghz_filter.py
.\.venv\Scripts\python.exe -m pytest -q tests
```

All 27 tests and 38 subtests passed including nine new tests. Next offline check: vary contaminant residue, physical noise and shot allocation independently. Keep the protocol fixed before any future hardware confirmation.
