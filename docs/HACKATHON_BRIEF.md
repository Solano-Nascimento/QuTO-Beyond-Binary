# QuTO Hackathon - Consolidated Briefing

This document compiles the relevant information from the transcribed presentation and the presenter's public challenge repository. Automatic transcription may contain errors; if anything conflicts, the official challenge README and the organizers' instructions are authoritative.

## 1. Core objective

The challenge is to prepare quantum states and convincingly demonstrate that entanglement is actually present.

The central concept is the **entanglement witness**: an observable quantity estimated from measurements that can certify entanglement under explicit assumptions.

The team must:

1. prepare entangled states;
2. measure enough observables to construct a witness;
3. prove or certify genuine multipartite entanglement;
4. clearly explain the methodology, uncertainty, and limitations;
5. scale the experiments to as many qubits as possible without compromising the validity of the evidence.

The three main evaluation axes are:

- theoretical and experimental correctness;
- variety of qualitatively distinct states;
- number of qubits effectively entangled.

## 2. Part 1 - IQM Spark

The first part is a warm-up on the five-qubit processor and represents 30% of the total evaluation.

### Main requirements

- prepare at least **two qualitatively distinct entangled states**;
- use all five qubits;
- demonstrate genuine multipartite entanglement of all five qubits for each state;
- choose and justify an entanglement-witness method;
- optimize for Spark's star topology;
- report how shots were selected and analyzed;
- do not select only the results that support the desired conclusion.

Examples of state families include GHZ, W, ring/linear cluster, and Dicke states. The final choice should prioritize genuinely distinct states and a certification method the team can explain clearly.

### Part 1 submission data

Submit the notebook/code link and an Excel or CSV file with one row per state. The presenter's repository specifies these columns:

`State type | Method | Result (entanglement) | Threshold (to prove entanglement) | Error bar (of different runs for your result) | Margin | Raw / processed | optimizations`

Use at least **10 independent runs** with the same circuit and separate jobs. Report the mean as the result and the standard deviation across those runs as the error bar.

The margin is:

- `(result - threshold) / error bar` when entanglement requires `result > threshold`;
- `(threshold - result) / error bar` when entanglement requires `result < threshold`.

A positive margin certifies entanglement under the selected witness.

### Part 1 scoring

- **1:** entanglement claimed but not certified for all five qubits;
- **2:** one state type certified;
- **3:** two distinct state types certified, with error bars and raw data;
- **4:** level 3 plus either a difficult third state such as W/Dicke, or a witness cross-checked against tomography;
- **5:** level 4 plus either a device-independent proof such as a Mermin/Svetlichny violation, or an experimental identification of the main error source documented in the optimization entry.

## 3. Part 2 - Scaling on IQM Resonance

The second part is the main component and represents 70% of the total evaluation. The goal is to apply the same reasoning to IQM Resonance systems and build the most convincing evidence possible.

Resonance provides systems larger than Spark, with systems on the order of dozens of qubits. The presentation mentioned an Emerald system with up to 54 qubits and other smaller systems; availability, topology, and calibration must be checked at experiment time.

### Scaling strategy

The team must decide how to distribute effort between:

- increasing the number of entangled qubits;
- demonstrating more state families;
- improving certification quality;
- optimizing the circuit for the actual topology and hardware.

The scoring allows the team to choose the split between the number of genuinely multipartite-entangled qubits and the number of different orthogonal states. Each category must receive at least 10%, and together they account for 40% of Part 2.

### Part 2 submission data

Submit the code link, explanations for theoretical correctness and implementation sophistication, and one table row per state with:

`State type | Method | Result (entanglement) | Threshold (to prove entanglement) | Std-dev (of different runs for your result, at least 10) | Margin | Raw / processed | Link to notebook`

The judging criteria are:

1. theoretical correctness - 25%;
2. sophistication of implementation and hardware-specific adjustments - 35%;
3. number of genuinely multipartite-entangled qubits - 10% to 30%;
4. flexibility and number of different orthogonal states - 10% to 40%.

Potential bonus points come from scaling to hundreds or thousands of qubits, experimentally identifying the most important reason more qubits cannot be entangled, or presenting another cool and surprising idea.

## 4. Statistical integrity

The result must not be constructed by selecting only favorable shots or successful executions.

Keep:

- raw counts for every returned result;
- total requested and received shots;
- circuit and backend configuration;
- an identifier for every execution;
- transpilation and layout parameters;
- code version and execution date;
- failures, incomplete executions, and discarded attempts, with justification.

For Parts 1 and 2, every shot counts and raw results must always be reported. Readout-error mitigation may be included as an additional processed row, but it must be clearly labeled.

The report must clearly distinguish local simulation, fake-backend results, transpilation analysis, and real hardware results. Simulations and fake-backend metrics must not be presented as QPU measurements.

## 5. Hardware considerations

Before running experiments, analyze:

- current topology and connectivity;
- one- and two-qubit gate errors;
- readout errors;
- system calibration and availability;
- logical-to-physical mapping;
- depth and number of two-qubit gates;
- routing cost and decomposition into native gates.

Relevant techniques include selecting higher-quality qubits, layout and routing optimization, dynamical decoupling, readout-error mitigation, and scheduling/pulse analysis when applicable. These techniques must be reported separately from raw measurements and applied reproducibly.

## 6. Environment and resources

Resources indicated in the presentation and reference materials:

- QCentroid LaunchPad for development and testing;
- IQM Resonance for access to quantum computers;
- IQM Academy for tutorials;
- IQM Docs for library and API documentation;
- starter notebooks for connecting to Resonance;
- support for Qiskit or Cirq, according to the team's preference.

The presenter's repository provides a Resonance sign-up link: <https://resonance.iqm.tech/sign-up/iqmentanglementchallenge>. It states that signing up provides 500 extra Resonance credits. Ask the IQM mentors about pulse-level access or additional credits.

For Spark access, use the LINKS tutorial on QCentroid or ask the QubiTo organizers. Never commit tokens, passwords, or credential files to the repository.

## 7. Verified submission and reference materials

The presenter repository identifies the challenge as **IQM Challenge - Witness My Entanglement!**. Its stated task is to:

1. prove entanglement for at least one state;
2. do so for a wide range of qualitatively distinct states;
3. entangle a large number of qubits.

Code and key results are submitted through the Google Form: <https://docs.google.com/forms/d/e/1FAIpQLScv-GBCsWWsjfMqS17qo2vZuNP8gHMln1oqiMin1acDNKOKMw/viewform?usp=sharing&ouid=116245164692680856692>. The README explicitly recommends checking the form early because several fields must be completed and it should not be left until the last minute.

The repository also contains these useful reference notebooks:

- `README.ipynb` - challenge overview, CHSH background, and submission requirements;
- `Routing_to_specific_qubits.ipynb` - routing/layout considerations;
- `connecting_to_Resonance.ipynb` - Resonance connection workflow;
- `Stay_in_touch.ipynb` - organizer/mentor communication context.

Each winning team member receives a cryptographically verifiable certificate and 250 USD in additional IQM Resonance credits, according to the repository README.

## 8. Current repository status

The repository already contains a GHZ implementation and related studies:

- backend-independent GHZ preparation;
- a witness based on Z and X measurements;
- ideal and noisy simulations;
- local scalability studies;
- offline routing analysis;
- a notebook prepared for a LAGRANGE execution, with QPU execution disabled by default;
- simulated results kept separate from real results.

This work covers an important part of the preparation for Part 1, but we still need to:

- validate the content against the official challenge README;
- implement and analyze at least one additional qualitatively distinct state;
- confirm the certification method for each state;
- run the local tests;
- obtain explicit approval before consuming real QPU shots;
- populate submission tables only with correctly classified results.

## 9. Recommended work plan

### Phase A - Requirements and baseline

1. Read the official README, Google Form, and example notebooks.
2. Record the expected input and output formats.
3. Confirm the backend, topology, shot count, and submission format.
4. Keep the team repository as the single source of truth for shared code.

### Phase B - Local validation

1. Run the existing tests.
2. Reproduce the GHZ simulations.
3. Verify witness and uncertainty calculations.
4. Compare at least two state families.
5. Generate reproducible tables and plots.

### Phase C - Spark

1. Confirm the physical connectivity of the five qubits.
2. Transpile circuits for the actual topology.
3. Run measurement circuits with enough shots.
4. Preserve raw results.
5. Calculate the witness and uncertainty across at least 10 independent jobs.
6. Document limitations and failures.

### Phase D - Resonance

1. Select a backend based on calibration and connectivity.
2. Choose a physical layout and routing strategy.
3. Evaluate depth and two-qubit gates before execution.
4. Run scalable and reproducible experiments.
5. Compare qubit count, state variety, and certification quality.
6. Separate raw, mitigated, and simulated measurements.

### Phase E - Submission

1. Consolidate code and notebooks.
2. Generate the required Excel/CSV table using the exact column names.
3. Check that every number has an identifiable source.
4. Prepare the presentation with methodology, evidence, uncertainty, and limitations.
5. Complete the submission form before the final deadline.

## 10. Open questions

Before finalizing the strategy, confirm:

- which README is the latest official version;
- which states, backends, and shot counts are mandatory;
- whether the exact table column names have changed;
- the final submission deadline;
- available credits and tokens;
- which Resonance backend will be used;
- whether QCentroid requires a specific solver function or output format.

