# Experiment decisions and historical controls

See the [experiment index](../EXPERIMENT_INDEX.md) for archives and the [later review](../../submission/final_review/README.md) for supplemental results. This record carries no pending execution instructions.

| Question | Outcome |
|---|---|
| Can the original Part 1 results be cross-checked? | Ten fresh tomography jobs passed. The Mermin series crossed the conditional threshold. Timing reduced context dependence without establishing locality. The dominant error remains unresolved. |
| Does the QB16 extension work? | Ten fresh Emerald Cluster-21 jobs passed half credit. Earlier incomplete and superseded runs were excluded. |
| Can the same strategy reach 22? | The selected QB8 extension missed the fixed-setting test. A separate randomized stabilizer series passed using 960 fresh draws. |
| Which Garnet clusters can be recounted? | [Cluster-15 passed and Cluster-16 missed](../research/GARNET_CLUSTER.md). Cluster-14 lacks its raw records. The eight Cluster-12 labels passed separately. |
| Did the other targets pass? | Four GHZ-10 targets and both Emerald grids passed their respective family tests. Ideal orthogonality does not imply orthogonal noisy outputs. |

## Earlier Emerald reference experiment

The three historical acquisitions below used the same path and returned the same calibration ID. The [paired pilot](../../results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a), [witness-only job](../../results/raw/cluster/56de67f0abed4bce886b923366f5c3e4) and [reference batch](../../results/raw/cluster/182b04afb7c5406b8e17fd262341673b) each returned 4,096 shots per witness setting.

| Acquisition | Even pass | Odd pass | Raw score | Individual lower 95% |
|---|---:|---:|---:|---:|
| 22/24 pilot, 22-site pair | 0.73096 | 0.74121 | 0.47217 | 0.44512 |
| Witness only | 0.73071 | 0.73975 | 0.47046 | 0.44341 |
| References and witness | 0.71191 | 0.70947 | 0.42139 | 0.39434 |

Increasing shots alone shrinks the penalty but leaves the expected score unchanged. One acquisition of each design cannot establish a batching effect, a queue advantage or a time trend.

### Can the two reference patterns predict the other four?

Fit one error rate per site and prepared bit using the all-zero and all-one histograms. Multiply the corresponding 22 success probabilities to predict a perfect string. The four reserved patterns give the following retrospective check. Each pattern appeared once, so time and pattern can be confounded.

| Repeated pattern, q0 first | Predicted | Measured | Measured minus predicted, percentage points |
|---|---:|---:|---:|
| 0101 | 0.81200 | 0.72852 | −8.35 |
| 1010 | 0.76491 | 0.83008 | +6.52 |
| 0011 | 0.85430 | 0.81982 | −3.45 |
| 1100 | 0.72703 | 0.69458 | −3.24 |

**QB26 is the strongest lead.** With logical q8 prepared in 1, it returned 0 in 458/4,096 all-one shots (11.18%), 44/4,096 for 1010 (1.07%) and 421/4,096 for 1100 (10.28%). Eight of 88 site comparisons flagged after Holm adjustment. One of 84 adjacent-pair checks flagged. In 1010, QB26 and QB34 failed together 10 times versus 0.73 expected from the observed marginals.

This rules against using the two-pattern fit as a transferable correction here. Preparation, measurement, spectator states and drift are still confounded. In the batch there were 201 more rejected outcomes across both settings than in the witness-only job. Only 16 of that difference came from outcomes failing any check touching QB26 (461 to 477). The other 185 failed elsewhere while passing those checks. This partition of totals cannot attribute the loss to a faulty site. Retain all checks and all shots.

**Reproduction.** Use `interleaved_circuit_order` in the [batch manifest](../../results/raw/cluster/182b04afb7c5406b8e17fd262341673b/plan.json). Witness indices are 0 and 3. The generic `circuits` field has a different order. Reverse each count key to q0-first and compare each bit to the first 22 bits of the repeated pattern. For each held-out site, use two-sided Fisher tests on its error/success counts versus the matching fitted bit. Within each held-out pattern, test adjacent error indicators with two-sided Fisher tests on the 2×2 joint counts. Apply Holm at 5% separately to 4 × 22 and 4 × 21 tests. These exploratory screens assume independent shots. For the rejection split, intersect each failed set from [syndromes](../../src/cluster_diagnostics.py) with logical centers {7, 8, 9} and count each shot at most once.

## Equal-shot simulations

Each cell is the mean of five simulated **individual lower limits** at 8,192 shots per repetition. Parentheses give the number above 0.5. Two colors bound fidelity through joint passes. Random stabilizers estimate it from signed Pauli terms. Their raw scores measure different quantities.

| Layout | Two colors, 2 × 4,096 | Random, 512 × 16 | Random, 1,024 × 8 |
|---|---:|---:|---:|
| Archived 20 | 0.45548 (0/5) | 0.52761 (5/5) | 0.55691 (5/5) |
| Archived 20 plus QB54 | 0.43023 (0/5) | 0.50344 (3/5) | 0.53357 (5/5) |
| Archived 22 | 0.40054 (0/5) | 0.49510 (1/5) | 0.53147 (5/5) |

Use the [Emerald model](../../src/cluster_emerald.py) for calibration `b578d9a8-71ee-43aa-84aa-603f88a4775f`, parallel CZ and [the sampling procedure](../../src/cluster_random.py). Use the explicit paths above instead of recomputing the 21-site path with `choose`. For each size n and circuit count k, use the two integers from `SeedSequence([42, n, k, rep]).generate_state(2)` for setting selection and Aer sampling, respectively, with rep 0–4. Use Aer stabilizer, one thread and the second seed for the two-color arm. The local calibration export is required to reproduce the model.

The simulated two-color **mean score** at 20 is 0.48252 versus 0.54641 measured. The [assignment model](../research/CLUSTER_READOUT.md) also fails consistency checks. Five draws of the experiment give no reliable hardware success probability. A fake-backend compilation of the first 1,024-draw Cluster-22 set found one preparation prefix, direct wiring, depth five and 21 CZ gates per circuit.
