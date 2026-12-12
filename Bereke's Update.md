## Bereke's Update

Committed and pushed the verified GHZ deliverables to `feature/bereke-ghz` as **`930deac`**. I verified the remote branch points to that commit. No branches were merged or rebased, and no QPU jobs were submitted.

The 56-file commit adds the GHZ-10 ten-run raw archive and separate Star baseline, the LAGRANGE [pilot hash audit](./results/processed/ghz/lagrange_pilot_hash_audit/FINDINGS.md), updated [GHZ documentation](./GHZ_CERTIFICATION.md), the [reconciliation report](./results/processed/ghz/RECONCILIATION_REPORT.md), and a prepared [PR description](./results/processed/ghz/INTEGRATION_PR_DESCRIPTION.md).

The [offline submission notebook](./notebooks/ghz_submission_reproduction.ipynb) executed all 5 code cells with zero errors and reproduced the official values from archived counts. The [Part 1](./results/processed/ghz/GHZ_PART1_SUBMISSION.csv) and [Part 2](./results/processed/ghz/GHZ_PART2_SUBMISSION.csv) GHZ-only CSVs use the respective official headers and contain only ten-run confirmations. **11 focused modular tests and 4 Z/X witness tests passed.** The normal pytest invocation remains affected by the existing environment mismatch; no dependencies were changed.

Bekzhan’s archived GHZ-15 pilot independently recomputed to score `0.509848545792909` and direct 95% lower bound `0.4895655166631207`. It is documented as an **uncertified single pilot**, alongside GHZ-20, and excluded from the submission rows.

The remaining integration work is team review of the prepared PR, shared cross-state CSV assembly, and resolution of pre-existing local edits to `notebooks/ghz_resonance.ipynb` and `src/ghz_experiments.py`. The LAGRANGE pilot-selection caveat remains in the documentation.


-----

GHZ reconciliation and submission preparation are complete.

Branch: feature/bereke-ghz
Commit: 930deac

Delivered:
- Verified raw experimental archives and statistical results.
- Mathematical GHZ proof and experimental limitations.
- Recovered LAGRANGE pilot circuit fingerprint.
- Offline reproducible submission notebook (5/5 cells executed successfully).
- Official Part 1 and Part 2 GHZ submission CSVs.
- Reconciliation report and integration PR description.
- All 15 focused witness tests passed.

Bekzhan's GHZ-15 pilot was independently verified: score 0.5098485, lower bound 0.4895655. It remains an uncertified pilot and is excluded from the confirmation tables.

The GHZ deliverables are ready for team review and integration into feature/ghz.

Remaining work: PR review, shared cross-state CSV assembly and final submission.
## 12 December 2026 — Progress log setup

- Renamed this file to `Bereke's Update.md` to match the requested name and retained the prior GHZ reconciliation notes.
- Adopted this file as Bereke's per-request progress log on `feature/bereke-ghz`. Future completed requests will add a concise entry and be committed and pushed on that branch.
- This step changed documentation only; no QPU jobs, simulations, or shared team files were changed.

## 12 December 2026 — GHZ integration PR

- Created [PR #5](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/pull/5) from `feature/bereke-ghz` into `feature/ghz` using the prepared integration description. The GHZ reconciliation commit `930deac` is included.
- Refreshed the read-only base reference to `6388f2c`. Reviewed all 360 PR paths through GitHub's paginated file API: no unrelated paths. GitHub reports the PR as `MERGEABLE` / `CLEAN`.
- Preserved existing local edits. No merge, rebase, QPU job, or experimental-record change was made.
