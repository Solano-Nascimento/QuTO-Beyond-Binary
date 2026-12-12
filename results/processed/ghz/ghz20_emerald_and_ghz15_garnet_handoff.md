# GHZ hardware data handoff

## Emerald GHZ-20 modular pilot (archived hardware data)

- Jobs: `01a26bf1-7870-7360-95aa-35153d2c8318` (Z), `01a26bf1-d502-75c1-a7d3-23d430807106` (E0–E19); 2732 Z shots and 273 shots per E setting, 8192 returned shots total.
- Solano estimator (`k=20`): `P_Z = 0.5186676427525623`; `coherence_filter = 0.2351648351648352`; `residue_correction_d = 0.0`.
- Modular witness score: `0.37691623895869875`; direct one-sided 95% lower bound: `0.3566332098289105` (penalty `0.020283029129788226`). Genuine 20-qubit entanglement was not certified by this raw protocol.
- Physical mapping, logical q0–q19 order: `QB3, QB4, QB7, QB8, QB9, QB10, QB12, QB13, QB16, QB17, QB18, QB19, QB20, QB21, QB24, QB25, QB26, QB33, QB34, QB42`. Each logical qubit was measured directly into its same-index classical bit.
- Calibration ID: `b578d9a8-71ee-43aa-84aa-603f88a4775f`; created `2026-12-12 05:15:42.060875+00:00`; preflight captured `2026-12-12T20:28:12.471569+00:00`. These are archived calibration data, not a new measurement.
- No post-selection or readout mitigation was applied. Raw histograms, circuit fingerprints, job metadata and calibration snapshot are in `results/raw/ghz/ghz20_emerald_modular_pilot_20261212T202812Z_104b3c03/`.

Archived calibration readout probabilities (decimal units; assignment error and conditional `0→1` / `1→0` errors):

| Logical qubit | Physical qubit | Assignment error | 0→1 | 1→0 |
|---:|---|---:|---:|---:|
| 0 | QB3 | 0.0150 | 0.0116 | 0.0184 |
| 1 | QB4 | 0.0123 | 0.0084 | 0.0162 |
| 2 | QB7 | 0.0089 | 0.0070 | 0.0108 |
| 3 | QB8 | 0.0119 | 0.0092 | 0.0146 |
| 4 | QB9 | 0.0104 | 0.0068 | 0.0140 |
| 5 | QB10 | 0.0183 | 0.0120 | 0.0246 |
| 6 | QB12 | 0.0087 | 0.0082 | 0.0092 |
| 7 | QB13 | 0.0217 | 0.0066 | 0.0368 |
| 8 | QB16 | 0.0195 | 0.0046 | 0.0344 |
| 9 | QB17 | 0.0135 | 0.0116 | 0.0154 |
| 10 | QB18 | 0.0075 | 0.0056 | 0.0094 |
| 11 | QB19 | 0.0260 | 0.0142 | 0.0378 |
| 12 | QB20 | 0.0209 | 0.0146 | 0.0272 |
| 13 | QB21 | 0.0143 | 0.0092 | 0.0194 |
| 14 | QB24 | 0.0091 | 0.0076 | 0.0106 |
| 15 | QB25 | 0.0107 | 0.0096 | 0.0118 |
| 16 | QB26 | 0.0153 | 0.0150 | 0.0156 |
| 17 | QB33 | 0.0169 | 0.0104 | 0.0234 |
| 18 | QB34 | 0.0137 | 0.0154 | 0.0120 |
| 19 | QB42 | 0.0208 | 0.0132 | 0.0284 |

## Existing GHZ-15 Garnet modular preflight for Bekzhan

- Source: Bekzhan PR #2 Tree; logical-order mapping `QB1, QB2, QB3, QB4, QB5, QB6, QB7, QB8, QB9, QB10, QB11, QB13, QB14, QB15, QB19`; root `QB4`. The 14 selected physical CZ edges are archived in `results/processed/ghz/bekzhan_pr2_preflight/pr2_ghz12_15_witness_preflight.json`.
- Primary Solano witness: `k=15`, settings `Z,E0,…,E14` in order. Each E_j uses angle `πj/15` on every logical qubit, sign `(-1)^j`, then `RZ(-angle)`, `H` and direct measurement.
- Saved 8192-shot allocation: `2732 Z + 15 × 364 E`; direct one-sided 95% Hoeffding penalty `0.020283029129788226`; certify only if the lower bound exceeds 0.5.
- Saved fake-backend native preflight: 14 CZ gates per setting, depth 11 (Z) / 12 (E), zero SWAPs/routing, common preparation-prefix SHA-256 `32debe318f2a4f04e6bdf1feb044949638ecb53adbc062900eafd20742fe419f`. This is an offline reference, not a live Garnet submission validation.
- Reference calibration ID: `a013d180-1e85-4d9b-a2ff-815de30795a4`. Revalidate live calibration, exact circuit fingerprints, physical mapping and classical wiring before any hardware execution.
