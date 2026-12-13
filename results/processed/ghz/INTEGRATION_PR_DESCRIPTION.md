# PR: Reconcile Bereke's GHZ evidence and submission documentation

**Base:** `feature/ghz` · **Head:** `feature/bereke-ghz`

## Summary

- Archive the verified Garnet GHZ-10 Tree ten-run raw records, circuit preflight, analysis notebook, CSV row and Star comparison baseline.
- Preserve the derived LAGRANGE pilot circuit-payload hash audit without changing its original raw sidecar. Retain the undocumented pilot-selection caveat.
- Add `GHZ_CERTIFICATION.md`, current GHZ result documentation, an executed offline reproduction notebook and GHZ-only Part 1 and Part 2 CSVs with official headers.
- Record the independently checked Garnet GHZ-15 modular pilot as an uncertified single run. Keep the GHZ-15/20 pilots out of confirmation rows. The GHZ-15 raw archive remains on the base branch.
- Independently verify Bekzhan's GHZ-14 pilot plus nine follow-ups from the raw archives already on `feature/ghz`, and add only derived scores, the new official Part 2 row and documentation to this PR.

## Verification

- Archived counts reproduce GHZ-5, GHZ-10, GHZ-13, GHZ-14 and GHZ-20 results; all 62 associated job IDs are unique. The separate GHZ-15 pilot contains two further IDs and all 16 requested histograms.
- `notebooks/ghz_submission_reproduction.ipynb` executed offline: six code cells, zero errors; its result assertions match the GHZ-only CSVs.
- Focused tests: 11 modular/handoff pytest tests and four Z/X witness unittest tests passed. No QPU connection or expensive simulation was used.
- Original raw records and historical confidence calculations are unchanged. Only two newly imported processed GHZ-10 CSVs had line endings normalized.

## Integration notes

- `src/ghz_filter.py` is byte-identical across branches; keep the base copy. Bekzhan owns `src/hardware/*` and shared submission files. This PR does not modify them.
- The local untracked `STAGE_0.md`, `STAGE_1.md`, `src/ghz_audit.py`, `src/ghz_filter_study.py` and `tests/test_ghz_filter.py` are byte-identical to base and are not part of this PR.
- The working tree also contains pre-existing local changes to `notebooks/ghz_resonance.ipynb` and `src/ghz_experiments.py`; they were excluded. Review documentation links and final cross-state table assembly with the team. No merge or rebase was attempted, so merge conflicts remain untested.

## Submission scope

`results/processed/ghz/GHZ_PART1_SUBMISSION.csv` contains the ten-run LAGRANGE GHZ-5 row. `results/processed/ghz/GHZ_PART2_SUBMISSION.csv` contains the ten-run Garnet GHZ-10, GHZ-13 and GHZ-14 rows. GHZ-14 is the largest certified GHZ size in these archives; the GHZ-15 and GHZ-20 pilot lower bounds are below 0.5. The GHZ-14 per-job records do not separately expose result calibration or QPY, so their manifest calibration and fingerprint agreement should not be presented as independent provider-payload verification. Shared team CSVs and final cross-state submission choices remain with the integration owners.
