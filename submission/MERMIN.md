# Five-party Mermin test on LAGRANGE

The [organizer rubric](https://github.com/Nik-SteinFraunh/PoliToHackathonEntanglement/blob/main/README.ipynb)
lists a Mermin or Svetlichny test as an alternative Level 5 route. The
applicability of its local measurement assumptions is a separate question.

## Score and normalization

Label the two binary observables at site j by X and Y. Code readout bits
0 and 1 as +1 and −1. For a setting s let E(s) be the expectation of the
product of the five outcomes. Define

$$M_5 = \mathrm{Re}\left\langle\bigotimes_{j=0}^4(X_j+iY_j)\right\rangle
=\sum_{s:\,n_Y(s)\,\mathrm{even}}(-1)^{n_Y(s)/2}E(s).$$

There are one, ten and five terms with zero, two and four Ys. The score is
unnormalized. For ideal Pauli measurements X+iY = 2|0⟩⟨1|. The ideal
GHZ+ value is 16, also the algebraic maximum. For deterministic local
assignments each factor has modulus √2 and an odd multiple of π/4 as phase.
Five factors give real part ±4. Convexity bounds the local score by 4.
The offline check enumerates all 1,024 assignments.

### Quantum biseparable bound

For m parties write z_m for the expectation of the complex product.
The single-party modulus is at most √2. For m ≥ 2 it is at most 2^(m−1).
To see this, one may dilate binary POVMs locally to projective ones on a
common extended space (each setting uses the same embedded input).
Jordan's lemma reduces two reflections per site to blocks of dimension
at most two. Commuting one-dimensional blocks may be embedded as a common
eigenstate of signed Pauli observables. In each qubit block choose a basis
putting both axes in the equatorial plane. Then X+iY is off-diagonal with
off-diagonal magnitudes 2a and 2b satisfying a²+b²=1 by its Hilbert–Schmidt norm.

The tensor product couples only complementary bit strings. In each such
pair the magnitude of its expectation on a unit vector is at most
2^(m−1) times the sum of two products of complementary local factors.
This sum is ≤1 by Cauchy–Schwarz on the first two sites (all other
factors ≤1). Mixtures of blocks preserve the bound. On a product across
a cut, the complex expectation factorizes. A 1|4 cut gives √2 × 8 and
a 2|3 cut gives 2 × 4. Convex mixtures across cuts therefore obey
**M₅ ≤ 8√2**. A singleton returning +1 for both inputs and an appropriately
phased four-party GHZ state attaining 8 exp(−iπ/4) saturate it.

This is the arbitrary-local-measurement bound. The trusted Pauli fidelity
witness assumes known measurement operators. A device-independent
entanglement witness instead allows unknown local operators and dimension,
but requires a common quantum source independent of the chosen inputs
and a local response at each party. Merely beating 4 excludes a fully
local hidden-variable model under those conditions. It does not certify
GME. Even beating 8√2 is not a test of genuine multipartite nonlocality.
For example a hybrid model can fix one party to +1 and let the other
four coordinate their parity using the omitted input inferred from the
even-Y promise. That reaches 16 on this restricted setting set.

## Physical implementation and inference

Logical q0…q4 map to QB3, QB1, QB2, QB4, QB5. Setting strings start at
q0 and readout keys are c4…c0. Parity is permutation invariant, but
marginals are not. The four-CZ native preparation is GHZ− in the standard
PRX convention. Reversing the root X and Y analyser axes implements the
logical Z frame change to GHZ+. The frozen native hashes include this
correction. Exact simulation checks each ideal outcome probability
(1 + signed coefficient × outcome parity sign)/32 and the wiring.
There is no second sign correction, mitigation or outcome rejection.

For R independent equal-size jobs, M is 16 times the mean of 16 × 512 × R
signed ±1 observations. Hoeffding's one-sided 95% penalty is

$$16\sqrt{2\ln(20)/(16\cdot512\cdot R)}.$$

This gives 0.432704596 for one job and 0.136833208 for ten. The primary
test requires ten valid dedicated jobs and a pooled lower limit strictly
above 8√2. Individual limits are marginal, not simultaneous. The challenge
margin divides the mean excess by the across-job sample SD (ddof 1).
Independent shot sampling is assumed. The interval does not cover drift,
selection effects, correlated shots or systematic errors.

### Measurement-context screen

For every pair of settings compare each nonempty subset of unchanged
sites using the subset parity expectation. These moments characterize
the observable marginal distributions. There are 80 setting pairs
sharing three sites and 40 sharing one, giving 600 comparisons. No
settings differ at just one site. Four-site marginal invariance cannot
be tested here. Use paired two-sided t tests on ten job differences,
Holm-adjusted separately within each dataset at 5%. These are diagnostic
tests assuming independent, approximately normal job differences.
They cannot isolate crosstalk, common readout, temporal drift or signaling.
A null screen cannot establish locality.

Randomizing circuit order across jobs reduces order confounding. It
does not supply independent spacelike input choices. All five sites share
a processor and measurements occur in batches. The numerical bound
comparison is conditional. This is neither a loophole-free Bell test
nor an unrestricted device-independent certification.

### References

- [Cao et al., PRL 133, 150201 (2024)](https://doi.org/10.1103/PhysRevLett.133.150201) discusses imperfect measurements and the Mermin GME witness.
- [Bancal et al., PRL 106, 250404 (2011)](https://doi.org/10.1103/PhysRevLett.106.250404) provides the device-independent GME framework. The derivation above fixes the five-party normalization used here.

## Retrospective evidence only

The ten [archived tomography jobs](../results/raw/ghz/ghz5_tomography_confirmation)
contribute 81,920 selected shots, excluding the exploratory pilot. This
analysis was chosen after acquisition. The mean is 12.05859375, sample
SD 0.123855437, standardized margin 6.014151 and pooled lower 11.921761.
All ten individual limits exceed 8√2 numerically. These data are excluded
from the prospective test.

Three of 600 marginal contrasts were flagged. All involve logical q4
(QB5) measured in X and the XXYYX context. The largest flagged difference
in the marginal ±1 expectation is −0.141797 for XXYYX versus YYXXX
(Holm p = 0.00844). The two contexts also occupy different positions in
a fixed acquisition order. Context dependence and temporal drift are
confounded, so a numerical exceedance alone is insufficient to establish
an unqualified device-independent result.

[Retrospective runs](../results/processed/ghz/ghz5_mermin/retrospective/runs.csv) ·
[Context diagnostics](../results/processed/ghz/ghz5_mermin/retrospective/contexts.csv) ·
[Frozen prospective protocol](../results/processed/ghz/ghz5_mermin/protocol.json)

## Prospective confirmation · 13 December 2026

[Protocol commit 79f917b](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/commit/79f917b)
preceded dispatch. Each independent job used all 16 settings in a shuffled
order (seed 516512 + run number). Ten fresh jobs returned all 81,920 shots.
No pilot or retrospective observations were included. The ten provider
timelines sum to 33.508089 execution seconds. Calibration
`78ca3e2f-e0df-4052-97f9-9072f9c10c58`, preparation, wiring and returned
circuit fingerprints matched. The default project and personal queue
were operator-confirmed. Project-wide history was unavailable.

| Statistic | Dedicated jobs |
|---|---:|
| Mean M₅ | 12.106250 |
| Sample SD | 0.142669361 |
| Quantum biseparable threshold | 11.313708499 |
| Challenge margin | 5.555093 |
| Pooled one-sided 95% lower | 11.969416792 |
| Individual lower limits exceeding 8√2 | 10/10 |

**The numerical criterion passed. The local measurement model is in doubt.**
Six of 600 comparisons were flagged after Holm correction, all involving
the single-site X marginal at q4 (QB5). For example the XXXXX minus XXYYX
expectation difference was +0.133984 (adjusted p = 0.00516), corresponding
to a 6.70 percentage point difference in the probability of bit zero.
This also appeared retrospectively (+0.122266). The difference persisted
despite changing acquisition order. This challenges context invariance,
without identifying the mechanism. The pooled statistical bound cannot
compensate for a context-dependent observable. The CSV reports the score
against the theoretical threshold, not a validated device-independent
proof. Level 5 remains for organizer review.

![Dedicated scores and limits](../results/processed/ghz/ghz5_mermin/prospective/violation.png)

[Offline notebook](../notebooks/ghz5_mermin.ipynb) ·
[Dedicated raw archives](../results/raw/ghz/ghz5_mermin) ·
[Runs and signed terms](../results/processed/ghz/ghz5_mermin/prospective/runs.csv) ·
[Context diagnostics](../results/processed/ghz/ghz5_mermin/prospective/contexts.csv)
