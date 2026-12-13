# Garnet linear cluster experiments · 13 December 2026

**13 Dec 2026 | [Final data and decision rule](../../submission/final_review/README.md)** Emerald Cluster-22 confirmed with 960 fresh random stabilizer draws across ten jobs. Mean 0.620573, pointwise lower 0.541572. Eight Garnet targets and both Emerald grids confirmed. All acquisitions complete. Older queue instructions below are historical.



## Resume here

**13 December 2026 | Cluster-15 confirmed**. [Archive](../../results/raw/garnet_confirm15_20261213-051104) and [all scores](../../results/raw/garnet_confirm15_20261213-051104/scores.json). Ten distinct fresh jobs, pilot excluded, 40,960 shots per color. Pilot circuit hashes matched. Independent pooling reproduced the report. Requested calibration 07812df3-2b4e-485c-869d-c38f5e4afb33. No readout inversion or postselection.

**Matched 15/16/17 screen completed**. The confirmed15 control reproduced half-credit certification in the one-job screen: score `0.540894`, lower `0.513850`. Candidate16 and candidate17 remained inconclusive. See [scores](../../results/raw/garnet_scale15_16_17_20261213-053253/scores.json) and [raw counts](../../results/raw/garnet_scale15_16_17_20261213-053253/job_000_rep00.json).

## Independent half-credit review

The implementation in `src/cluster_packing.py` and the proof in `CLUSTER_PACKING.md` passed the focused local suite: 23 cluster/layout tests cover threshold examples, ideal paths, disjoint supports, the cut pairing, native packing and Emerald 21 restart guards.

The exact half-credit rule is:

- no failed color generators: `1`;
- one failed check, or a simple failed set: `0`;
- disjoint failed supports: `1/2`.

The score is a conditional GME witness, not a fidelity lower bound. The independent half-credit result does not change the interpretation of a failed Cluster-16 run or retroactively certify Cluster-22/24.

## Offline layout search for 15–18 Garnet sites

`src.hardware.garnet_layout_study` ranks connected simple paths using the 1,000-shot edge benchmark. It then checks mock transpilation for zero routing CZ and equal witness preparation prefixes. The search is a Bell-agreement proxy, not a hardware noise model.

Machine-readable offline results are saved in [garnet_layout_search.csv](../../results/simulated/cluster_diagnostics/garnet_layout_search.csv).

## Live preflight completed · 13 December 2026

The 15/16/17 screen passed live native compilation on Garnet with no job submission:

- preflight folder: [garnet_scale15_16_17_20261213-052751](../../results/simulated/garnet_scale15_16_17_20261213-052751);
- backend: Garnet;
- requested calibration: `07812df3-2b4e-485c-869d-c38f5e4afb33`;
- 6 circuits and 1 planned job;
- 4,096 shots per circuit;
- 24,576 shots total;
- confirmed15: 14 CZ, 0 routing CZ, depth 5, paired prep hash `063c0ed4ab05942e`;
- candidate16: 15 CZ, 0 routing CZ, depth 5, paired prep hash `bfca16950f9bf9dd`;
- candidate17: 16 CZ, 0 routing CZ, depth 5, paired prep hash `6cedcc82524d3f50`.

The live preflight is only a compilation/calibration check. It does not verify readout, target preparation or final certification. Submission remains manual.

## 15/16/17 live submission · 13 December 2026

The 15/16/17 screen was submitted as one Garnet job:

- raw folder: [garnet_scale15_16_17_20261213-053253](../../results/raw/garnet_scale15_16_17_20261213-053253);
- job ID: `01a26dac-e5ed-70bb-8bcb-47bcef32887d`;
- 6 circuits;
- 4,096 shots per circuit;
- 24,576 shots total;
- manifest status: `collected`.
- raw job: [job_000_rep00.json](../../results/raw/garnet_scale15_16_17_20261213-053253/job_000_rep00.json);
- processed scores: [scores.json](../../results/raw/garnet_scale15_16_17_20261213-053253/scores.json).

Results have been collected and processed:

| Candidate | Original score/lower | Half-credit score/lower |
|---|---:|---:|
| Confirmed 15 | 0.510254 / 0.483210 | 0.540894 / 0.513850 |
| Candidate 16 | 0.469238 / 0.442194 | 0.499390 / 0.472346 |
| Candidate 17 | 0.431641 / 0.404597 | 0.475830 / 0.448786 |

The 15-qubit arm reproduces positive certification for half-credit and the original witness does not certify it. Candidate 16 and candidate 17 remain inconclusive and should not be repeated as confirmations.

`--submit` now uses `submit_and_collect`, waits for the provider result, writes `job_...json`, updates the manifest and creates `scores.json` before returning. `--collect` remains available only for recovery of an existing submitted ID.

CLI modes:

```powershell
# Offline simulation/preflight only
python -m src.hardware.garnet_study scale15_16_17 --offline

# Live native compilation/calibration check; no submission
python -m src.hardware.garnet_study scale15_16_17 --live

# Live submission; connects and asks for the exact manual confirmation
python -m src.hardware.garnet_study scale15_16_17 --submit
```

| Candidate | Mean edge agreement | Minimum edge agreement | CZ | Routing CZ | Mock depth |
|---|---:|---:|---:|---:|---:|
| Confirmed 15 | 0.977000 | 0.967000 | 14 | 0 | 7 |
| Candidate 15 | 0.976500 | 0.962000 | 14 | 0 | 7 |
| Confirmed 16 | 0.976000 | 0.962000 | 15 | 0 | 7 |
| Candidate 16 | 0.976333 | 0.962000 | 15 | 0 | 7 |
| Candidate 17 | 0.975875 | 0.962000 | 16 | 0 | 7 |

The confirmed 15 path remains the preferred control. Candidate 16 and candidate 17 slightly change the edge sum and endpoint supports. Candidate 16 is not a rerun of the completed `confirm16` layout. Candidate 17 was added to avoid assuming size 16 is the best target.

A 15/16/17 one-job screen is prepared in `garnet_study`:

- one Garnet job;
- six circuits: even/odd witness bases for candidates 15, 16 and 17;
- 4,096 shots per circuit;
- 24,576 shots total;
- one calibration context;
- no post-selection or readout mitigation.

The 15-qubit arm uses the completed confirmed15 path as the positive control. The 16/17 arms use the alternative edge-ranked paths and are not reruns of confirmed16.

The offline mode produced a valid ideal simulation. Live submission is manual and remains disabled unless the team confirms the layouts and budget.

| Method | Mean | Sample SD | Lower 95% | Individual passes |
|---|---:|---:|---:|---:|
| Half credit (primary) | 0.526770 | 0.016721 | 0.518218 | 4/10 |
| Two-color (secondary) | 0.496924 | 0.015887 | 0.488372 | 1/10 |

The decision changed on the same data. The 1,368 even and 1,077 odd outcomes with disjoint failures explain the gain of 2,445 / 81,920. Half credit tests GME under trusted measurements, common preparation across bases and independent shots. It does not bound fidelity. Keep the claim pooled and conditional. Review the proof before inclusion in submission materials.

**Cluster-16 completed, inconclusive** | [Archive](../../results/raw/garnet_confirm16_20261213-051420) and [scores](../../results/raw/garnet_confirm16_20261213-051420/scores.json). Ten distinct fresh jobs, same requested calibration as confirm15. Matching pilot hashes, pilot excluded. Pooled raw counts reproduced the scores from 40,960 shots per color. No individual run cleared either limit. Do not resubmit this series or add a certified row.

| Method | Mean | Sample SD | Lower 95% | Individual passes |
|---|---:|---:|---:|---:|
| Half credit (primary) | 0.490149 | 0.014089 | 0.481597 | 0/10 |
| Two-color | 0.454150 | 0.015206 | 0.445598 | 0/10 |

The 2,949 disjoint failures added 0.035999. Even removing the statistical penalty would leave the observed mean below threshold. For the original score, partition each nonempty failure set from src.cluster_diagnostics.syndromes by whether it intersects logical centers 0 through 13 (unchanged supports). At 15 sites, 19,582 shots failed a shared check and 1,024 failed only changed checks. At 16 sites the counts were 20,416 and 1,942. Of 1,752 extra rejections, 834 involved shared checks and 918 involved only changed checks. Separate acquisitions confound drift with layout. The most frequently failed 16-site checks centered on QB19 (6.48%), QB10 (5.98%) and QB15 (5.88%). Check neighbors too.

**Next chat** | Independently review the proof in CLUSTER_PACKING.md. Screen alternative 16-site paths offline with fixed shot budgets, compare shared supports, then prepare a matched pilot only for manual execution. Also evaluate sampled stabilizers on the same path under the 100-circuit Garnet cap. On Emerald verify the sixth ID before attempting any resumption. Do not mix calibration periods. Local changes may be uncommitted.

Reproduce both collected reports offline

```powershell
python -m src.hardware.garnet_study --collect results/raw/garnet_confirm15_20261213-051104
python -m src.hardware.garnet_study --collect results/raw/garnet_confirm16_20261213-051420
```

**Vote6 completed** | [Archive](../../results/raw/garnet_vote6_20261213-050218) | 2,048 shots. For bit 0, direct 4/512 errors vs vote 18/512. For bit 1, direct 19/512 vs vote 21/512. Combined direct 23/1,024 (2.25%) vs voting 39/1,024 (3.81%). The difference was mostly on bit 0. Keep direct readout. This one isolated test cannot separate gate noise from preparation, readout or drift. Do not generalize to other sites.

## Previous studies

**13 December 2026 | Current handoff** | Solano, branch feature/ghz. Operator runs live commands manually. No credentials in files. Check results/raw for existing folders before spending. The earlier 100-circuit limit incident is resolved. Both random studies were recovered. Do not resubmit them.

| Sites | Original lower | Half-credit lower | Random signed mean | Random lower |
|---|---:|---:|---:|---:|
| [14](../../results/raw/garnet_random14_20261213-045704/scores.json) | 0.519343 | 0.544733 | 0.653564 | 0.545388 |
| [17](../../results/raw/garnet_random17_20261213-045735/scores.json) | 0.337946 | 0.384821 | 0.537109 | 0.428933 |

Each replacement uses six random jobs (100 + 100 + 100 + 100 + 100 + 12 settings) and reuses the earlier fixed control. All seven IDs per size are distinct. Requested calibration matched. Do not count control copies twice. 12 replacement jobs added 16,384 shots. The four follow-ups now account for 25 valid jobs and 147,456 returned shots excluding the first pilot. A 0.000655 difference in lower limits at 14 does not establish superiority. At 17 the larger lower limit remains inconclusive.

Offline reproduction from the repository root in the active environment

```powershell
python -m src.hardware.garnet_study --collect results/raw/garnet_random14_20261213-045704
python -m src.hardware.garnet_study --collect results/raw/garnet_random17_20261213-045735
python -m src.hardware.garnet_study --collect results/raw/garnet_confirm14_20261213-044811
python -m src.hardware.garnet_study --collect results/raw/garnet_compare_20261213-044708
```

### Small manual pilots

**Scale pilot collected** | [15/16 raw folder and scores](../../results/raw/garnet_scale15_16_20261213-050117). 8,192 returned shots. Preparation hashes agree within each size. The global prefix flag is false because the two sizes differ. At 15 sites original 0.482910, half credit 0.511963, half-credit lower 0.473717. At 16 sites original 0.471191, half credit 0.502686, lower 0.464440. Both exploratory lower limits miss 0.5. Favor 15 sites for independent follow-up. At unchanged mean a fresh 10 x 8,192-shot series would need a mean above 0.508552. This is a planning threshold only.

**Vote sensitivity** | Synthetic Aer stabilizer, seed 123, 8,192 shots per setting. Apply symmetric readout flips 1% and two-qubit depolarization after each CZ. At strength 0.006 direct and majority errors totaled 156 and 70 per 16,384. At 0.04 they totaled 156 and 513. Copy faults can erase the benefit. See the collected vote6 result above.

Both passed ideal Aer and mock compilation. Both commands below reproduce collected archives offline. Use --offline instead for simulation. Each pilot saves job IDs, counts and scores automatically under results/raw/garnet_<mode>_<timestamp>. Repeating the command after submission checks the existing folder. Do not delete the folder to retry.

```powershell
python -m src.hardware.garnet_study --collect results/raw/garnet_scale15_16_20261213-050117
python -m src.hardware.garnet_study --collect results/raw/garnet_vote6_20261213-050218
```

* scale15_16 uses one job, 4 x 2,048 shots, two CZ layers. Append QB11 then QB16 to the 14-site path. Primary 15-site half credit, secondary 16-site. Compare lower limits against 0.5. Exclude pilots from fresh confirmation.
* vote6 uses one separate job, 4 x 512 shots. Prepare QB6 as 0 or 1. Measure QB6, QB7 and QB11 in both arms. Decode QB6 alone without copies or majority after two H-CZ-H copies. Compare errors separately per bit and averaged equally. This isolated diagnostic includes preparation and gate errors. It cannot certify GME or establish improvement on the full cluster.

Each folder holds a manifest with the ID list, circuit hashes, layout, shots and requested calibration. Collection adds one job file per ID and a scores.json report per folder. For a failed retrieval inspect the status and verify the existing ID in Resonance. The shared runner skips collect_failed records. Preserve partial records and recover by ID. Do not copy credentials into reports.

## Acquisition log

15 distinct follow-up IDs, 147,456 requested shots, common manifest calibration `07812df3-2b4e-485c-869d-c38f5e4afb33`. The runner stores histograms in submitted order. It does not independently record returned calibration IDs or result names. Keep the [first pilot](../../results/raw/cluster_garnet_20261213-042712) separate. Its primary 19-site limit was 0.30377. Its secondary 14-site half-credit limit of 0.52252 motivated confirmation.

| Archive | Jobs | Shots | Decision |
|---|---:|---:|---|
| [confirm14](../../results/raw/garnet_confirm14_20261213-044811) | 10 | 81,920 | Both circuit hashes match the pilot. Use all ten new jobs. Primary half credit, secondary original. |
| [compare](../../results/raw/garnet_compare_20261213-044708) | 1 | 32,768 | Compare alt17 minus base17 and three14 minus base14. Each contrast changes one factor. |
| [random14](../../results/raw/garnet_random14_20261213-044837) | 2 | 16,384 | Compare fixed and sampled settings at 14 sites. |
| [random17](../../results/raw/garnet_random17_20261213-044900) | 2 | 16,384 | Repeat at 17 sites. |

For confirmation require mean minus sqrt(ln(20)/40960) strictly above 0.5. Report sample SD, challenge margin (mean minus 0.5)/SD and every repetition. Half credit tests GME under trusted measurements and common preparation. It does not estimate target fidelity. Its numerical gain is guaranteed by construction. Check if the decision changes. Limits assume independent shots.

Each random arm uses 512 independent masks with replacement and 16 shots per mask. Seeds are 20261213 + n. Use the signed mean and subtract sqrt(2 ln(20)/512). Preserve duplicates, identities and signs. Fixed arms use two settings at 4,096 shots each. Different jobs may differ in drift and measurement context. Compare lower limits and costs. Do not add a half-credit correction to random terms.

## Hardware findings

[Cluster-14 confirmation](../../results/raw/garnet_confirm14_20261213-044811/scores.json) · 81,920 shots retained. Both methods pass on the same ten jobs. The pilot decision changed with half credit, but the pooled confirmation passes with either method.

| Method | Mean | Sample SD | Margin | Lower 95% | Individual passes |
|---|---:|---:|---:|---:|---:|
| Original | 0.536597 | 0.012748 | 2.871 | 0.528045 | 8/10 |
| Half credit | 0.562427 | 0.012050 | 5.181 | 0.553875 | 10/10 |

[One comparison job](../../results/raw/garnet_compare_20261213-044708/scores.json) · 32,768 shots. At 17 sites replacing the original path with the alternative increased half credit from 0.41516 to 0.45105. Both missed threshold. At 14 sites increasing CZ depth from two to three reduced half credit from 0.56152 to 0.51453. The corresponding lower limits were 0.53448 and 0.48748. Retain two layers as baseline. These single contrasts do not establish a causal noise mechanism.

## Next experiments

1. Replicate promising layout or schedule contrasts in fresh randomized blocks. Verify native timing because compiled CZ depth alone cannot establish pulse timing.
2. Simulate redundant readout for 14 sites, protecting up to three sites subject to connectivity. Include decoder errors, added gate time and idle losses. Validate known patterns before using decoded data. [Prior sensitivity tests](CLUSTER_TRADEOFF.md).
3. Recheck Emerald calibration before any new work. [Cluster-21](../../results/raw/cluster_confirmation/emerald21_v1) has five completed local records and a sixth submitted ID. Use `python -m src.cluster_scale_series` for offline status. Avoid pooling across calibrations or duplicating the sixth job. [Manual 22-site plan](CLUSTER_PACKING.md).

For offline circuit and ideal-state checks run `python -m src.hardware.garnet_study compare --offline`, replacing compare with confirm14, random14 or random17 as needed. All four passed locally. No new hardware run is required for reproduction.
