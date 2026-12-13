# IQM results | 13 December 2026

## Team handoff

* [Published Part 1](PART_1_published.csv) and [published Part 2](PART_2_published.csv) mirror [integration commit 80a75ed](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/80a75edadbd26d86d375ecc4f653fe0c50df4907/submission). Use these if no additional evidence is published.
* [Expanded Part 2 CSV](PART_2_candidate.csv) preserves the ten official rows and appends eleven supplemental results. All rows link to the [merged notebook](../../notebooks/part2_resonance.ipynb). [Per-run scores](confirmation_runs.csv) give sample SD, margin (mean minus 0.5 divided by SD) and one-sided 95% lower bounds. The eight labels and the two grids use simultaneous bounds within each family. Cluster-22 uses a pointwise bound. Thirty distinct jobs provided 826,880 shots for these additions. Targets within each family shared jobs.
* [Job ledger](jobs.csv) covers the recent campaigns. Earlier 21/22 fixed-basis data are linked in [the audit](../../docs/research/EMERALD_21_22_AUDIT.md). From the repository root run `python -m src.final_cluster_audit` for offline recounts and `python -m src.final_packet` to refresh the archive.

## What the data support

| Experiment | Evidence | Interpretation |
|---|---|---|
| Emerald linear 21 | Original lower 0.483977, half-credit mean 0.521509 and lower 0.512957 | Largest confirmed size with two colors. Half credit is a GME score. |
| Emerald linear 22 | Fixed half-credit lower 0.496782. Random pilot mean 0.619629 and lower 0.543137 | Different estimators. Sixteen batches form one pilot of 1,024 random stabilizers with eight shots each. |
| Garnet Cluster-12 | Eight ideal orthogonal graph labels, simultaneous lowers 0.6330 to 0.6511 | Ten fresh jobs. Label recovery 89.40% and 87.24% by basis. No claim of perfectly orthogonal noisy outputs. |
| Emerald grids | 3x3 mean 0.661743, lower 0.652253. 2x5 mean 0.697217, lower 0.687727 | Two-color witness, 12 and 13 CZ respectively, ten fresh jobs. |
| [Readout context](neighbors.csv) | QB26 prepared in 1. Wrong-zero rate rose from 1.76% to 10.99% when QB25 and QB34 changed together from 00 to 11, averaging over QB18 | Effects in CSV are fractions. Context dependence limits independent readout correction. Exclude corrected GHZ-15 from claims. |
| [DD](dd.csv) | GHZ-14 and GHZ-15 on minus off were -0.00781 and -0.03516 | Four jobs, no observed gain. Drift may contribute. |
| [Mermin](pilot_tests.csv) | Simultaneous lower bounds 0.74744, 0.72899, 0.69696 for 6, 7, 8 | Only 6 and 7 exceed 1/sqrt(2) under local measurement assumptions. No device-independent claim. |

Two colors use constant settings, n-1 CZ gates on a path and two parallel CZ layers. Joint checks lose signal as errors accumulate. Random settings trade extra circuits for direct fidelity estimation. All entanglement claims assume trusted measurements, matched preparation and independent sampling. Bounds do not cover the full exploratory search.

## Completed Cluster-22 confirmation

[Ten fresh runs](../../results/raw/emerald_screen_confirm22_v1/confirmation.csv) yielded a mean of **0.620573**, sample SD 0.024615, margin 4.8983 and a pointwise one-sided 95% lower bound of **0.541572**. This passes 0.5 independently of the pilot. The largest confirmed size is 22. The ledger contains 57 jobs and 1,195,520 shots across all recent campaigns.

Same 22-site path, fresh seed 2026121323, ten independent jobs of 96 uniform signed stabilizer draws with replacement, eight shots each. Keep all draws. Exclude the pilot. Use only a complete series. The primary one-sided 95% lower bound is mean minus sqrt(2 ln(20)/960). Require strictly above 0.5. The denominator counts settings. Sample SD is across ten job means. The last row of confirmation_runs.csv uses this pointwise bound. The first ten rows use simultaneous bounds within the two families. No new hardware run is required.
