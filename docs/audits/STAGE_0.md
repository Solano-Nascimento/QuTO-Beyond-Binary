# Stage 0 | LAGRANGE GHZ-5 audit

Base 9d446b507eabc2fa0c696c814bb472f2bba7291f on feature/ghz. Local additions only. From the project root run `.venv\Scripts\python.exe -m src.ghz_audit`. New files: this report and `src/ghz_audit.py`. No backend access or changes to the archive. The older empty-directory statement in README_GHZ.md predates these records.

## Evidence

The script follows the ad2d80a0 manifest once, matches CSV to JSON, verifies ten distinct completed job IDs, recomputes each estimate and checks the aggregate summary. One pilot at 14:24 UTC and nine follow-ups beginning at 14:38 on December 12, 2026. All have heralding off, initial and final logical order QB3, QB1, QB2, QB4, QB5, depth 7, four two-qubit gates and zero SWAPs per basis. CZ is inferred from the native star design. Bit interpretation assumes direct classical wiring (q0 rightmost). Native instructions and separate per-basis preparation hashes are unavailable. Nine metadata records share native_circuit_sha256 14143f3a61080a5eb0e1de15d8432a850554471b6b93a72ee4368fac06f8961c. The pilot has no such field. Its influence on protocol selection is undocumented. Treat the aggregate as exploratory. Freeze protocol, wiring and preparation hashes before any independent ten-job confirmation.

| Hardware, k=1 | Value |
|---|---:|
| Shots Z / X per job | 1024 / 1024 |
| Pooled shots per basis | 10240 |
| Z counts 00000 / 11111 | 4968 / 3514 |
| P_Z / P_X | 0.82832031 / 0.90029297 |
| C_1 / D_1 | 0.80058594 / 0.17167969 |
| Mean lower-bound estimate / sample SD | 0.72861328 / 0.01203503 |
| Challenge margin (not a Gaussian significance) | 18.99566 |
| Historical penalty / one-sided 95% lower limit | 0.02684184 / 0.70177144 |
| Nine follow-ups only, mean / SD | 0.72840712 / 0.01274633 |
| Archived QPU seconds / credits charged | 8.737676 / unknown |

The estimate bounds fidelity in expectation with trusted measurements. The historical union bound assumes independent shots and comparable preparations across bases. Descriptive job variation and the pilot sensitivity check cannot establish stationarity.

## Readout hypothesis

All result IDs match calibration 78ca3e2f-e0df-4052-97f9-9072f9c10c58. Its quality set dates to 02:43 UTC, about 12 hours before acquisition. Unsuffixed SSRO fields give conditional assignment proxies a=P(1|0), b=P(0|1). Reference preparation details are missing. For an ideal GHZ, averaging the two independent channel columns gives the Z endpoints. In X the conditional mean sign is (b-a)+(1-a-b) times the input sign. Uniform even parity cancels every proper nonempty product, leaving the products of offsets and slopes. The script checks these expressions against density-matrix evolution and a classical channel after rotation.

| Scenario | p(00000) | p(11111) | P_X | Z/X score |
|---|---:|---:|---:|---:|
| Hardware | .48516 | .34316 | .90029 | .72861 |
| Ideal | .50000 | .50000 | 1 | 1 |
| Readout | .46114 | .39218 | .86012 | .71344 |
| Damping | .50005 | .46137 | .98030 | .94172 |
| Gate | .49316 | .49316 | .99007 | .97640 |
| Readout + damping | .46136 | .36219 | .84593 | .66948 |
| Readout + gate | .45502 | .38687 | .85297 | .69486 |
| All three | .45530 | .35730 | .83906 | .65166 |

Synthetic ablations use 0.005 two-qubit depolarization then 0.01 amplitude damping per participant after each logical CX when enabled. These are sensitivity probes without fitted timing. Hardware minus readout gives -0.02500 in Z and +0.04018 in X. Adding damping or gate errors in these scenarios moves X farther from the data. The mismatch discourages inversion. QB4 has 10.38% estimated 1-to-0 error, yet Z strings 10111 and 01000 give 349 and 133 counts versus 465 and 89 expected. The largest pair discrepancy is QB2/QB5 in Z, outcome 11, -0.05958 ± 0.00493. Correlations of the prepared state confound causal attribution.

Next diagnostic, subject to approval: interleave known 00000, 11111, 01010, 10101 references and hold out 00110 and 11001. Compare time blocks and joint residuals against independent predictions before mitigation.

## Marginal audit

Bits follow the listed physical labels. SE is sample SD across ten jobs divided by sqrt(10), conditional on fixed SSRO. No calibration uncertainty or multiplicity correction. Residual = observed minus model.

```text
basis qubits bits observed model residual SE
Z QB3 0 0.526855 0.504400 0.022455 0.003896
Z QB3 1 0.473145 0.495600 -0.022455 0.003896
Z QB1 0 0.538281 0.512900 0.025381 0.005153
Z QB1 1 0.461719 0.487100 -0.025381 0.005153
Z QB2 0 0.556250 0.507000 0.049250 0.005027
Z QB2 1 0.443750 0.493000 -0.049250 0.005027
Z QB4 0 0.559961 0.542600 0.017361 0.004440
Z QB4 1 0.440039 0.457400 -0.017361 0.004440
Z QB5 0 0.551367 0.510400 0.040967 0.004100
Z QB5 1 0.448633 0.489600 -0.040967 0.004100
Z QB3/QB1 00 0.510449 0.489432 0.021017 0.004392
Z QB3/QB1 01 0.016406 0.014968 0.001439 0.000808
Z QB3/QB1 10 0.027832 0.023468 0.004364 0.001001
Z QB3/QB1 11 0.445312 0.472132 -0.026820 0.004597
Z QB3/QB2 00 0.510840 0.483313 0.027527 0.004823
Z QB3/QB2 01 0.016016 0.021087 -0.005071 0.001457
Z QB3/QB2 10 0.045410 0.023687 0.021723 0.001954
Z QB3/QB2 11 0.427734 0.471913 -0.044179 0.004377
Z QB3/QB4 00 0.504687 0.485891 0.018796 0.004352
Z QB3/QB4 01 0.022168 0.018509 0.003659 0.001020
Z QB3/QB4 10 0.055273 0.056709 -0.001435 0.001375
Z QB3/QB4 11 0.417871 0.438891 -0.021020 0.004049
Z QB3/QB5 00 0.512598 0.485898 0.026699 0.003724
Z QB3/QB5 01 0.014258 0.018502 -0.004244 0.001072
Z QB3/QB5 10 0.038770 0.024502 0.014268 0.001970
Z QB3/QB5 11 0.434375 0.471098 -0.036723 0.004196
Z QB1/QB2 00 0.509766 0.484564 0.025202 0.004643
Z QB1/QB2 01 0.028516 0.028336 0.000179 0.001432
Z QB1/QB2 10 0.046484 0.022436 0.024048 0.001981
Z QB1/QB2 11 0.415234 0.464664 -0.049429 0.005478
Z QB1/QB4 00 0.503809 0.487651 0.016158 0.004514
Z QB1/QB4 01 0.034473 0.025249 0.009224 0.001128
Z QB1/QB4 10 0.056152 0.054949 0.001203 0.001296
Z QB1/QB4 11 0.405566 0.432151 -0.026585 0.004920
Z QB1/QB5 00 0.509570 0.487166 0.022404 0.004256
Z QB1/QB5 01 0.028711 0.025734 0.002977 0.001328
Z QB1/QB5 10 0.041797 0.023234 0.018563 0.001990
Z QB1/QB5 11 0.419922 0.463866 -0.043944 0.004775
Z QB2/QB4 00 0.506348 0.481597 0.024750 0.004492
Z QB2/QB4 01 0.049902 0.025403 0.024500 0.001756
Z QB2/QB4 10 0.053613 0.061003 -0.007389 0.001966
Z QB2/QB4 11 0.390137 0.431997 -0.041861 0.005114
Z QB2/QB5 00 0.511719 0.481084 0.030635 0.004350
Z QB2/QB5 01 0.044531 0.025916 0.018615 0.002510
Z QB2/QB5 10 0.039648 0.029316 0.010333 0.001686
Z QB2/QB5 11 0.404102 0.463684 -0.059583 0.004932
Z QB4/QB5 00 0.510938 0.484232 0.026705 0.003363
Z QB4/QB5 01 0.049023 0.058368 -0.009344 0.002139
Z QB4/QB5 10 0.040430 0.026168 0.014262 0.002270
Z QB4/QB5 11 0.399609 0.431232 -0.031623 0.004801
X QB3 0 0.483008 0.504400 -0.021392 0.005081
X QB3 1 0.516992 0.495600 0.021392 0.005081
X QB1 0 0.520898 0.512900 0.007998 0.003760
X QB1 1 0.479102 0.487100 -0.007998 0.003760
X QB2 0 0.529102 0.507000 0.022102 0.003823
X QB2 1 0.470898 0.493000 -0.022102 0.003823
X QB4 0 0.492578 0.542600 -0.050022 0.002665
X QB4 1 0.507422 0.457400 0.050022 0.002665
X QB5 0 0.531543 0.510400 0.021143 0.006549
X QB5 1 0.468457 0.489600 -0.021143 0.006549
X QB3/QB1 00 0.247266 0.258707 -0.011441 0.005712
X QB3/QB1 01 0.235742 0.245693 -0.009951 0.004645
X QB3/QB1 10 0.273633 0.254193 0.019440 0.004434
X QB3/QB1 11 0.243359 0.241407 0.001953 0.004150
X QB3/QB2 00 0.247949 0.255731 -0.007782 0.004563
X QB3/QB2 01 0.235059 0.248669 -0.013611 0.003941
X QB3/QB2 10 0.281152 0.251269 0.029883 0.003875
X QB3/QB2 11 0.235840 0.244331 -0.008491 0.004164
X QB3/QB4 00 0.232129 0.273687 -0.041559 0.003326
X QB3/QB4 01 0.250879 0.230713 0.020166 0.003647
X QB3/QB4 10 0.260449 0.268913 -0.008463 0.004321
X QB3/QB4 11 0.256543 0.226687 0.029856 0.004401
X QB3/QB5 00 0.257617 0.257446 0.000171 0.005084
X QB3/QB5 01 0.225391 0.246954 -0.021564 0.004316
X QB3/QB5 10 0.273926 0.252954 0.020972 0.004530
X QB3/QB5 11 0.243066 0.242646 0.000421 0.005364
X QB1/QB2 00 0.273926 0.260040 0.013885 0.002744
X QB1/QB2 01 0.246973 0.252860 -0.005887 0.003010
X QB1/QB2 10 0.255176 0.246960 0.008216 0.003824
X QB1/QB2 11 0.223926 0.240140 -0.016215 0.004866
X QB1/QB4 00 0.250488 0.278300 -0.027811 0.004375
X QB1/QB4 01 0.270410 0.234600 0.035810 0.004426
X QB1/QB4 10 0.242090 0.264300 -0.022211 0.003576
X QB1/QB4 11 0.237012 0.222800 0.014212 0.003654
X QB1/QB5 00 0.283398 0.261784 0.021614 0.003544
X QB1/QB5 01 0.237500 0.251116 -0.013616 0.004298
X QB1/QB5 10 0.248145 0.248616 -0.000471 0.005500
X QB1/QB5 11 0.230957 0.238484 -0.007527 0.004931
X QB2/QB4 00 0.265234 0.275098 -0.009864 0.003253
X QB2/QB4 01 0.263867 0.231902 0.031965 0.004962
X QB2/QB4 10 0.227344 0.267502 -0.040158 0.002780
X QB2/QB4 11 0.243555 0.225498 0.018056 0.003752
X QB2/QB5 00 0.281543 0.258773 0.022770 0.004456
X QB2/QB5 01 0.247559 0.248227 -0.000669 0.003177
X QB2/QB5 10 0.250000 0.251627 -0.001627 0.006107
X QB2/QB5 11 0.220898 0.241373 -0.020474 0.005564
X QB4/QB5 00 0.260547 0.276943 -0.016396 0.004608
X QB4/QB5 01 0.232031 0.265657 -0.033626 0.005459
X QB4/QB5 10 0.270996 0.233457 0.037539 0.003721
X QB4/QB5 11 0.236426 0.223943 0.012483 0.002828
```
