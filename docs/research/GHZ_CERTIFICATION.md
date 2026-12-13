# GHZ certification: proof, statistics, and archived hardware evidence

This document describes Bereke's GHZ analysis. The executable estimators are `src/ghz_witness.py` and Solano's `src/ghz_filter.py`; the [offline submission notebook](../../notebooks/ghz_submission_reproduction.ipynb) reads archived counts. No readout mitigation or post-selection is used in the reported hardware results.

## Fidelity threshold

Let \(|G_n\rangle=(|0^n\rangle+|1^n\rangle)/\sqrt2\) and \(F=\langle G_n|\rho|G_n\rangle\). Across every nontrivial bipartition, \(|G_n\rangle\) has two equal Schmidt coefficients. The squared overlap of any pure state separable across that cut is at most \(1/2\); convexity gives \(F\leq1/2\) for every biseparable mixture. A **valid lower confidence bound** strictly above \(1/2\), under the stated measurement assumptions, certifies genuine \(n\)-partite entanglement. Equality does not certify it. Z endpoint population alone is insufficient: the incoherent mixture of the two endpoints has \(P_Z=1\) and \(F=1/2\).

## Original two-setting witness

Define \(\Pi_Z=|0^n\rangle\langle0^n|+|1^n\rangle\langle1^n|\), \(\Pi_X=(I+X^{\otimes n})/2\), \(P_Z=\mathrm{Tr}(\rho\Pi_Z)\), and \(P_X=\mathrm{Tr}(\rho\Pi_X)\). The projectors commute and \(\Pi_Z\Pi_X=|G_n\rangle\langle G_n|\). Their joint eigenvalues obey \(\Pi_Z\Pi_X\succeq\Pi_Z+\Pi_X-I\), so

\[F\geq S_1=P_Z+P_X-1.\]

The Z circuit counts \(0^n\) and \(1^n\). The X circuit applies H on each qubit and counts even parity. One Z and one X histogram must come from the same declared preparation and mapping.

## Solano's modular witness

For integer \(1\leq k\leq n\), let \(d=(-n)\bmod k\), \(w_i=1\) for the first \(n-d\) logical qubits and \(w_i=2\) for the remaining \(d\), and \(m=\sum_iw_i/k\). Setting \(E_j\), \(j=0,\ldots,k-1\), measures \(\bigotimes_i M(\pi j w_i/k)\), with \(M(\theta)=\cos\theta X+\sin\theta Y\). Its circuit implements RZ\((-\theta)\), H, then direct measurement on each logical qubit. Write its parity expectation as \(e_j=2P_{\mathrm{even},j}-1\) and define

\[C_k=\frac1k\sum_{j=0}^{k-1}(-1)^{jm}e_j.\]

For a computational bit string \(x\), this character sum is one exactly when \(\sum_iw_ix_i\equiv0\pmod k\), and zero otherwise. Both GHZ endpoints survive. Let \(R\) be the other surviving strings, which occur in complementary pairs, and let \(D=\sum_{x\in R}\rho_{xx}\), estimated from the **matched Z histogram**. Then \(C_k=2\operatorname{Re}\rho_{0^n,1^n}+2\sum_{\{x,\bar x\}\subset R}\operatorname{Re}\rho_{x,\bar x}\). Positivity of each 2-by-2 principal minor gives \(2|\rho_{x,\bar x}|\leq\rho_{xx}+\rho_{\bar x\bar x}\). Consequently,

\[S_k=\frac{P_Z+C_k-D}{2}\leq\frac{P_Z+2\operatorname{Re}\rho_{0^n,1^n}}{2}=F.\]

The correction \(D\) is essential for intermediate \(k\); for example, unwanted complementary populations can otherwise masquerade as endpoint coherence. With \(k=1\), \(D=1-P_Z\) and \(C_1=2P_X-1\), recovering \(S_1\). With \(k=n\), weights are all one and only the endpoints survive: \(D=0\), and \(S_n=F\) in expectation with trusted measurements. Intermediate residue sets need not be nested, so larger \(k\) is not guaranteed to improve every finite-shot result. The ordered settings are always Z, E0, …, E\(k-1\); logical bit 0 is the rightmost character in a Qiskit count key.

## Confidence and repeated runs

`src.ghz_witness.hoeffding_fidelity_lower_bound` retains the historical one-sided \(1-\alpha\) **union bound** for Z/X: subtract \(\sqrt{\ln(2/\alpha)/(2N_Z)}+\sqrt{\ln(2/\alpha)/(2N_X)}\) from \(S_1\). Do not silently replace this penalty when comparing historical results.

`src.ghz_filter.estimate` uses a direct one-sided Hoeffding bound on \(S_k\). A Z sample has range \(R_Z=1\) for \(k<n\) and \(R_Z=1/2\) for \(k=n\); each E sample has range \(1/k\). At \(\alpha=.05\), subtract

\[\delta_k=\sqrt{\frac{\ln(1/\alpha)}2\left(\frac{R_Z^2}{N_Z}+\sum_{j=0}^{k-1}\frac{1}{k^2N_j}\right)}.\]

Certify a run only when \(S_k-\delta_k>0.5\). Across independent complete runs, report the arithmetic mean, sample SD (ddof 1), absolute margin \(\bar S-0.5\), and challenge margin \((\bar S-0.5)/s\) when \(s>0\). These descriptive margins are not confidence bounds. A pooled shot-level bound applies to the average prepared state under independent shots and trusted settings; with drift it need not certify each run. A single pilot has no across-run SD or challenge margin. Multiple prespecified witness claims on the same samples require a declared primary claim or adjusted simultaneous error budget.

## Hardware results and limits

| Series | Runs | Mean/raw score | Sample SD | 95% pooled/direct lower | Interpretation |
|---|---:|---:|---:|---:|---|
| LAGRANGE GHZ-5, Z/X | 10 | 0.72861328125 | 0.01203502953463441 | 0.7017714432283289 | Certified; exploratory selection caveat below |
| Garnet GHZ-10 Tree, Z/X | 10 | 0.59765625 | 0.015093780103345871 | 0.5708144119783289 | Certified |
| Garnet GHZ-13 Tree, k=13 | 10 | 0.6013309896545621 | 0.010013674769613125 | 0.5949169326647947 | All ten runs certified |
| Garnet GHZ-14 Tree, k=14 | 10 | 0.5687620468843017 | 0.011780408900433657 | 0.5623479898945342 | All ten runs certified |
| Garnet GHZ-15 Tree, k=15 | 1 | 0.509848545792909 | N/A | 0.4895655166631207 | Pilot; **not certified** |
| Emerald GHZ-20 Tree, k=20 | 1 | 0.37691623895869875 | N/A | 0.3566332098289105 | Pilot; **not certified** |

Bekzhan's GHZ-14 pilot and nine follow-ups are archived on `feature/ghz` under `results/raw/ghz14_garnet_modular_pilot_20261213-024606/` and `results/raw/ghz14_garnet_modular_9reps_20261213-030301/`. The [derived validation](../../results/processed/ghz/ghz14_garnet_modular_validation.json) records all ten full-precision individual scores, direct confidence limits and 20 distinct job IDs without copying raw counts. Each complete run returned 2,732 Z and 390 shots at each of 14 E settings: 81,920 shots overall. The ten-run mean minus 0.5 is 0.06876204688430165, the standardized margin is 5.836983033905589, and the pooled direct penalty is 0.0064140569897673805. Nine follow-ups alone have mean 0.5687763946914752, sample SD 0.012494917853828546, standardized margin 5.504349488012166 and pooled lower 0.5620153849815458. All ten per-run lower bounds exceed 0.5. Both manifests and the dry run agree on the calibration ID, fixed layout `QB2,QB3,QB4,QB5,QB6,QB7,QB8,QB9,QB10,QB11,QB13,QB14,QB15,QB19`, 13 CZ gates, depth 11/12, zero routing CZ, direct wiring, preparation fingerprint `e90c206364f7ad37` and all setting fingerprints. The per-job files do **not** separately record result calibration or a submitted QPY payload; calibration and fingerprint checks are therefore archive-manifest consistency checks, not independent provider-payload verification.

The GHZ-15 values were independently recomputed with `src.ghz_filter.estimate` from Bekzhan's archived `origin/feature/ghz:results/raw/ghz15_garnet_modular_pilot_20261213-022850/ordered_counts.json`: \(P_Z=0.6134699853587116\), \(C_{15}=0.4062271062271062\), \(D=0\), 2,732 Z shots and 364 shots at each of 15 E settings. Its two jobs are `01a26c28-c22c-774b-9872-9360d884b464` and `01a26c28-c357-7050-b11c-e2c2e0c888e0`; all 16 settings returned their requested shots. One complete pilot is one observation, irrespective of its two jobs. The earlier planned/cancelled attempt is distinct and is not included.

The original LAGRANGE pilot's raw sidecar has no circuit hash. Read-only provider retrieval of its saved submitted circuits produced SHA-256 `14143f3a61080a5eb0e1de15d8432a850554471b6b93a72ee4368fac06f8961c`, identical to all nine follow-ups. This does **not** document how the pilot protocol was selected. The ten-run series should retain that exploratory selection caveat; the nine-follow-up-only mean and sample SD are 0.7284071180555556 and 0.012746333440683955. Original raw records and historical confidence calculations have not been changed.

Certification assumes representative independent shots from a stable preparation, trusted measurement axes and correct classical wiring. Readout and gate errors, calibration drift, correlated shots, or a changing state can undermine those assumptions. Calibrated error rates and circuit fingerprints are provenance data, not a proof of measurement correctness or identical pulse schedules. Hardware runs above used no post-selection or readout mitigation. Synthetic studies are stored separately and do not count as hardware confirmations. The GHZ-15 and GHZ-20 pilot scores must not enter the official confirmation CSVs.
