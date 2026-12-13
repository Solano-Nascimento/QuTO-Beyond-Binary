# GHZ witness work for the IQM challenge

This directory contains GHZ code, notebooks, tests, and archived hardware
results. The original LAGRANGE GHZ-5 series and Garnet GHZ-10, GHZ-13 and
GHZ-14 series each have ten complete independent runs. Single Garnet GHZ-15 and
Emerald GHZ-20 modular pilots did not meet the direct 95% certification rule.
See [GHZ_CERTIFICATION.md](GHZ_CERTIFICATION.md) for the proof, confidence
rules, exact results, and limitations; use the
[offline submission notebook](../../notebooks/ghz_submission_reproduction.ipynb) to
recompute official GHZ rows from raw counts. The older execution and simulation
sections below describe their original workflows and do not imply that QPU
jobs should be repeated.

| Hardware series | Runs | Mean/raw score | Sample SD | 95% pooled/direct lower | Status |
|---|---:|---:|---:|---:|---|
| LAGRANGE GHZ-5 Z/X | 10 | 0.72861328125 | 0.01203502953463441 | 0.7017714432283289 | Certified; pilot selection undocumented |
| Garnet GHZ-10 Tree Z/X | 10 | 0.59765625 | 0.015093780103345871 | 0.5708144119783289 | Certified |
| Garnet GHZ-13 Tree modular | 10 | 0.6013309896545621 | 0.010013674769613125 | 0.5949169326647947 | Certified |
| Garnet GHZ-14 Tree modular | 10 | 0.5687620468843017 | 0.011780408900433657 | 0.5623479898945342 | Certified |
| Garnet GHZ-15 Tree modular | 1 | 0.509848545792909 | N/A | 0.4895655166631207 | Pilot; not certified |
| Emerald GHZ-20 Tree modular | 1 | 0.37691623895869875 | N/A | 0.3566332098289105 | Pilot; not certified |

The LAGRANGE pilot's circuit hash was recovered from the archived provider job
definition and matches all nine follow-ups. Its historical sidecar still lacks
that field, and its influence on protocol selection is undocumented. Preserve
that caveat when presenting the ten-run result.

## Environment and files

Use the existing Conda environment `lagrange` and its `Python (LAGRANGE)`
Jupyter kernel. The checked environment has Python 3.12.16, Qiskit 2.1.2,
Qiskit Aer 0.17.1, IQM Client 37.0.0, NumPy 2.5.5, Pandas 3.1.2, and
Matplotlib 3.11.2. These packages import successfully. No dependency was
installed or upgraded. `pytest` is absent, so the tests use Python's standard
`unittest` module.

| File                                                      | Purpose                                                                  |
| --------------------------------------------------------- | ------------------------------------------------------------------------ |
| `src/ghz.py`                                            | Backend independent GHZ preparation; no measurements.                    |
| `src/ghz_witness.py`                                    | Z/X measurement circuits and raw-count witness.                          |
| `src/ghz_lagrange.py`                                   | IQM connection, live topology check, and transpilation comparison.       |
| `src/ghz_experiments.py`                                | Explicitly gated independent jobs and immediate raw JSON/CSV saving.     |
| `src/ghz_analysis.py`                                   | Run statistics, plots, and separate Part 1 export.                       |
| `src/ghz_noise.py`                                      | GHZ-only Aer stabilizer simulations with Pauli and readout noise.        |
| `src/ghz_plots.py`                                      | Noise, scalability, and offline routing figures.                         |
| `src/ghz_resonance.py`                                  | GHZ transpilation preflight on a caller-supplied IQM backend; no jobs.   |
| `notebooks/ghz_simulation.ipynb`                        | Executed local Aer validation and illustrative simulated plots.          |
| `notebooks/ghz_noise_scaling.ipynb`                     | Executed local 5–50 qubit noise and topology study.                     |
| `notebooks/ghz_lagrange.ipynb`                          | LAGRANGE workflow; connection and QPU execution default to disabled.     |
| `notebooks/ghz_resonance.ipynb`                         | Read-only Garnet topology, calibration, and GHZ transpilation preflight. |
| `tests/test_ghz.py`                                     | Positive, negative, routing, and persistence tests.                      |
| `results/raw/ghz/`                                      | LAGRANGE, Garnet, and Emerald raw GHZ records and calibration metadata.  |
| `GHZ_CERTIFICATION.md`                                 | Final proof, statistics, results, and experimental limitations.          |
| `notebooks/ghz_submission_reproduction.ipynb`         | Offline archived-count reproduction of official GHZ rows.               |
| `results/processed/ghz/GHZ_PART1_SUBMISSION.csv`       | GHZ-5 confirmation row with exact Part 1 headers.                       |
| `results/processed/ghz/GHZ_PART2_SUBMISSION.csv`       | GHZ-10, GHZ-13 and GHZ-14 confirmation rows with exact Part 2 headers.  |
| `results/simulated/ghz/`                                | Clearly labeled local simulation data and plots.                         |
| `results/processed/ghz/live_backend_transpilation.json` | Read-only live LAGRANGE topology and circuit comparison; zero QPU jobs.  |
| `results/processed/ghz/part1_submission_template.csv`   | GHZ-only row with result, error bar, and margin blank.                   |

The root `.gitignore` excludes `tokens.json` and `.env` files. The pilot notebook
uses a configured external credentials file through the IQM client's
`IQM_TOKENS_FILE` mechanism; credentials are never copied
into this repository. Its contents are never printed or saved by this work.
Do not run the local `хакатон/user login/__main__.py` helper in a shared output
stream: that helper prints the access token after login.

## Witness and interpretation

For a prepared state $\rho$ on $n\geq2$ qubits, define

$$
\Pi_Z=|0^n\rangle\langle0^n|+|1^n\rangle\langle1^n|,
\qquad
\Pi_X=\frac{I+X^{\otimes n}}{2}.
$$

The Z circuit estimates $P_Z=\mathrm{Tr}(\rho\Pi_Z)$ from the all-zero and
all-one bitstrings. The X circuit applies a Hadamard to each qubit and estimates
$P_X=\mathrm{Tr}(\rho\Pi_X)$ from even-parity bitstrings. The projectors commute,
and $\Pi_Z\Pi_X=|\mathrm{GHZ}_n\rangle\langle\mathrm{GHZ}_n|$. For commuting
projectors, $\Pi_Z\Pi_X\succeq\Pi_Z+\Pi_X-I$. Therefore

$$
F_{\mathrm{GHZ}}\geq F_{\mathrm{lower}}=P_Z+P_X-1.
$$

Across any bipartition, GHZ has equal Schmidt coefficients. Every biseparable
state has GHZ fidelity at most $1/2$, so a **true** fidelity lower bound strictly
above $0.5$ certifies genuine multipartite entanglement with trusted
measurements. The incoherent mixture of $0^n$ and $1^n$ has $P_Z=1$ but
$F_{\mathrm{lower}}=0.5$, showing why Z correlations alone do not suffice. The
two local settings and GME witness are based on [G. Tóth and O. Gühne,
*Physical Review Letters* **94**, 060501 (2005)](https://doi.org/10.1103/PhysRevLett.94.060501).

Sampled $\hat F_{\mathrm{lower}}>0.5$ alone is not a rigorous confidence claim.
`estimate_witness` reports a plug-in binomial standard error for the two
independent settings. `hoeffding_fidelity_lower_bound` gives a conservative
one-sided bound under independent shots from a stable state. For a confidence
level of $1-\alpha$, require that bound to exceed $0.5$ before claiming
statistically supported GME. Changes in calibration or state preparation
between runs need separate consideration. `pooled_hoeffding_bound` applies the
same bound to the shot-weighted average across completed runs. If quality
drifts, a pooled bound above 0.5 supports that at least one run was GME, not
that every run was GME. The across-run sample standard deviation, standard
error of the mean, and competition margin are descriptive; the margin is left
undefined if sample SD is zero.

## Local results

`notebooks/ghz_simulation.ipynb` executed with the `lagrange` kernel. It used
1024 shots per setting with fixed simulator seeds. All figures and JSON in
`results/simulated/ghz/` are local simulation outputs.

| Case                         | Exact value | Sampled $\hat P_Z$ | Sampled $\hat P_X$ | Sampled $\hat F_{\mathrm{lower}}$ | One-sided 95% lower bound |
| ---------------------------- | ----------: | -------------------: | -------------------: | ----------------------------------: | ------------------------: |
| Ideal GHZ-5                  |           1 |                    1 |                    1 |                                   1 |                  0.915119 |
| Product $|00000\rangle$    |         0.5 |                    1 |             0.515625 |                            0.515625 |                  0.430744 |
| Incoherent classical mixture |         0.5 |                    1 |             0.515625 |                            0.515625 |                  0.430744 |

Statevector fidelity was 1 to numerical precision for 2, 3, and 5 qubits.
Ten separate illustrative noisy simulator jobs (85% GHZ, 15% maximally mixed)
gave mean $\hat F_{\mathrm{lower}}=0.782715$, sample SD $0.010857$, and a
pooled one-sided 95% lower bound of $0.755873$.
These are **not hardware measurements** and must not go into the Part 1 table.

The installed `IQMFakeAdonis` star backend was used for offline routing. A
separate **read-only live LAGRANGE metadata check** also succeeded: physical
names are QB1, QB2, QB3, QB4, QB5 at indices 0 through 4, and the reported
couplings are (0,2), (1,2), (2,3), and (2,4). The explicit logical-to-physical
layout is `[2, 0, 1, 3, 4]`. The saved live comparison found the same metrics
for default and explicit QB3-centered transpilation:

| Setting | Depth | Gates excluding measurement/delay | Two-qubit gates | SWAPs |
| ------- | ----: | --------------------------------: | --------------: | ----: |
| Z       |     7 |                                13 |               4 |     0 |
| X       |     7 |                                10 |               4 |     0 |

Default Qiskit transpilation already put logical qubit 0 on QB3, so explicit
placement did not improve these live circuit metrics. This is a compilation
comparison only; it contains no measurement results and consumed no QPU shots.

Run the tests from the project root with:

```bash
conda run -n lagrange python -m unittest discover -s tests -v
```

The notebook can be re-run with the `Python (LAGRANGE)` kernel. Its plots and
JSON overwrite only its own simulated outputs.

## Local topology, noise, and 50-qubit scaling study

The newer `notebooks/ghz_noise_scaling.ipynb` uses only the Aer stabilizer
simulator and local IQM fake-backend metadata. It calls no IQM provider or QPU
`run` method. `src/ghz.py` now accepts optional `topology="star"`, `"chain"`, or
`"tree"` while preserving `create_ghz(n_qubits)` as the original star circuit.
`src/ghz_noise.py` contains the GHZ-only Pauli and readout noise model;
`src/ghz_plots.py` draws the study figures; `src/ghz_resonance.py` profiles GHZ
transpilation on a caller-supplied backend without connecting or executing.
These modules are separate from teammates' shared infrastructure.

The model applies independent depolarizing channels after logical CX gates
and independent symmetric readout flips. These are **illustrative model
parameters, not measured IQM gate or readout errors**. There is no idle
decoherence or hardware calibration in this sweep. Aer supports efficient
stabilizer simulation for Clifford circuits with Pauli and readout noise as
documented in the [IBM stabilizer simulation guide](https://qiskit.qotlabs.org/docs/guides/simulate-stabilizer-circuits).
The [IQM Qiskit guide](https://docs.iqm.tech/iqm-client/user_guide_qiskit.html)
describes the local fake backends used for offline routing.

All 15 ideal tests (five sizes times three logical graphs) returned
$P_Z=P_X=F_{\mathrm{lower}}=1$ at 1024 shots per setting. Every construction
uses $n-1$ CX gates. At 50 qubits, star and chain state depth are 50, while
the balanced binary tree depth is 10. Maximum logical degree is respectively
49, 2, and 3.

| Qubits | Tree depth | Largest tested CX depolarizing strength passing a per-point 95% bound | Exact critical symmetric readout flip, readout-only model |
| -----: | ---------: | --------------------------------------------------------------------: | --------------------------------------------------------: |
|      5 |          4 |                                                                    2% |                                                    5.968% |
|     10 |          5 |                                                                    2% |                                                    3.051% |
|     20 |          7 |                                                                    2% |                                                    1.542% |
|     30 |          8 |                                                                    1% |                                                    1.032% |
|     50 |         10 |                                                                  0.5% |                                                    0.621% |

The gate column is the largest point in a coarse finite-shot sweep that passed
the confidence check for each topology; it is **not an exact noise threshold**.
The readout column solves the exact ideal-GHZ readout-only model equation
$F_{\mathrm{lower}}=0.5$, without shot uncertainty. The largest observed
difference between sampled and exact readout-only values was 0.0262.

With illustrative CX depolarizing strength 0.005 and symmetric readout flip
0.01, 4096 shots per setting gave approximately the following values for each
topology:

| Qubits | Estimated $F_{\mathrm{lower}}$ | One-sided 95% lower bound | Bound above 0.5? |
| -----: | -------------------------------: | ------------------------: | :--------------: |
|      5 |                            0.891 |                     0.848 |       Yes       |
|     10 |                            0.781 |                     0.739 |       Yes       |
|     20 |                            0.584 |                     0.542 |       Yes       |
|     30 |                            0.420 |                     0.378 |        No        |
|     50 |                            0.156 |                     0.114 |        No        |

The one-sided bounds are **per point**, not a simultaneous confidence claim
for the entire sweep. Under the uniform logical CX noise model, topologies
have nearly identical witness estimates because they use the same number of
entangling gates. Their physical routing costs can differ greatly.

Offline profiles on representative fake IQM backends show this distinction:

| Fake backend and GHZ size | Star Z depth / two-qubit gates |     Chain |     Tree |
| ------------------------- | -----------------------------: | --------: | -------: |
| Adonis, 5                 |                          7 / 4 |    16 / 7 |   14 / 7 |
| Apollo, 20                |                        81 / 46 |   60 / 31 |  23 / 34 |
| Aphrodite, 50             |                      339 / 205 | 187 / 133 | 79 / 145 |

These are compilation metrics on fake backend topologies, **not IQM Resonance
hardware results**. The transpiler can decompose routing into native CZ gates,
so a zero count of remaining `swap` instructions does not imply free routing.
The tree has the lowest depth in these profiles, while the chain uses fewer
two-qubit gates than the tree at 20 and 50 qubits. The final choice should
use the actual target backend's current coupling graph, calibration, timing,
and native-gate cost once Bekzhan's shared hardware interface is available.

The study saves all 130 simulation points and their raw counts in
`results/simulated/ghz/ghz_noise_scaling.json`, a compact summary in
`ghz_noise_scaling_summary.csv`, and five figures in the same simulated
directory. It does not write into `results/raw/ghz/` or the shared results
tables. More shots reduce sampling uncertainty but cannot make a true witness
below 0.5 cross the theoretical threshold. Hardware readout mitigation, if
used later, should remain separate from raw results.

## LAGRANGE execution workflow

The [LINKS LAGRANGE documentation](https://pages.linksfoundation.com/links-iqm-spark/docs/)
describes the five-qubit star with QB3 in the center and CZ as the native
two-qubit gate. The [IQM Client 37 Qiskit guide](https://docs.iqm.tech/iqm-client/user_guide_qiskit.html)
documents `IQMProvider`, `transpile`, and batched `backend.run` calls.
The approved pilot and nine follow-up jobs are saved locally; the notebook's
QPU execution switch remains disabled by default.

1. Open the `QuTO-Beyond-Binary` checkout in VS Code and select the `lagrange`
   kernel for `notebooks/ghz_lagrange.ipynb`. The configured
   `TOKEN_FILE` points to an external file; the setup cell reports whether
   it is present without displaying its contents. Keep `EXECUTE_QPU=False`.
   Set `CONNECT_BACKEND=True` and run the first two code cells. The backend
   connection is a read-only metadata request. The topology check reads
   the real index-to-name mapping and coupling graph, then requires the
   documented QB3-centered star. Inspect both default and explicit-layout
   transpilation reports, including gate depth, total gates, two-qubit gates,
   SWAPs, and initial/final physical mappings. If topology differs, stop and
   revisit the mapping.
2. Obtain explicit approval to consume QPU resources. Set a fresh
   `EXPERIMENT_ID`, then set `EXECUTE_QPU=True` and run the gated cell. The
   configured pilot default is **one job** containing Z and X circuits with
   1024 shots each: two circuit executions and 2048 requested shots. For the
   full challenge experiment, set `INDEPENDENT_RUNS` to at least 10 before
   execution (10 jobs, 20 circuit executions, and 20,480 requested shots at
   the default shot count). IQM heralding is explicitly disabled, and no
   post-selection or readout mitigation is applied.
3. Check every `results/raw/ghz/<experiment_id>/run_XXX.json` and matching CSV.
   Each job is persisted before the next submission. A failed or short-shot
   run is recorded with its status and stops the sequence; it is never silently
   replaced. The raw counts retain every returned outcome. Use a new
   experiment identifier for a new attempt; the runner refuses to overwrite an
   existing experiment directory.
4. After one pilot job, the notebook reports $P_Z$, $P_X$, the fidelity lower
   bound, a one-sided 95% confidence lower bound, every raw count, and a Z/X
   histogram. It marks across-run standard deviation and margin as **N/A** and
   saves a separate pilot summary. After at least 10 completed runs, it also
   plots run witnesses, calculates the mean, sample SD (`ddof=1`), margin, and
   pooled bound, then writes a new GHZ-only Part 1 CSV in
   `results/processed/ghz/`. It does not modify the shared team table. Review
   statistical uncertainty before describing a hardware result as GME
   certification.

The live backend indexing and connectivity were confirmed in a read-only
request. The pilot notebook repeats that check before execution, since backend
calibration or availability may change.
The mathematical witness and runner are independent of LAGRANGE's topology, so
the same two measurement settings can be used later with an IQM Resonance
backend and a separately verified layout.

## IQM Resonance Garnet read-only preflight

Open `notebooks/ghz_resonance.ipynb` in the `lagrange` kernel. It requests a
separate Resonance API token through `getpass()` and passes it directly to
`IQMProvider` for the 20-qubit `garnet` backend. It does not read the LAGRANGE
`tokens.json` file or store the Resonance token. The notebook keeps
`EXECUTE_QPU=False` and contains no `backend.run` call.

After connecting, it inspects the live coupling map, native gates, pinned
calibration set, and available scalar quality metrics. The existing GHZ
preflight module then compares Star, Chain, and Tree Z/X circuits at 5, 10,
15, and 20 qubits. The metadata, 24-row routing table, and depth/two-qubit
gate/SWAP plot are saved under `results/processed/ghz/resonance_preflight/`
without credentials. These are compilation metrics, not QPU measurements.
