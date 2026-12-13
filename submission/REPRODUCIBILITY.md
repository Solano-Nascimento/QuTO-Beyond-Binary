# Reproduce the two submission notebooks offline

Use a complete checkout of [feature/ghz](https://github.com/Solano-Nascimento/QuTO-Beyond-Binary/tree/feature/ghz) with the original directory structure. Both notebooks import local modules from `src/` and read archived data from `results/` and `submission/`, including `submission/final_review/`. Downloading only the notebooks or CSVs is insufficient. Neither notebook needs credentials, provider access or a calibration download.

## Environment

The tested Python 3.12 environment used Qiskit 2.1.2, qiskit-aer 0.17.1, iqm-client 37.0.0 (including the IQM Qiskit adapter), NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, Matplotlib 3.11.2, pylatexenc 2.11 and nbconvert 7.17.2. Jupyter needs an IPython kernel in the same environment. These are observed versions, not a dependency lock. Use pytest for the optional tests.

## Execution

Activate the environment and run from the repository root. Use a fresh kernel for each notebook, with assertions enabled. The commands write copies to a temporary directory and leave the checked-in notebooks and tables unchanged.

```bash
out=$(mktemp -d)
python -m jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.kernel_name=python3 --ExecutePreprocessor.timeout=600 \
  --output-dir="$out" notebooks/part1_lagrange.ipynb notebooks/part2_resonance.ipynb
echo "$out"
```

Alternatively select that environment in Jupyter and run each notebook from the first cell. Avoid batch execution of other notebooks, which include live acquisition code. The [table builder](../src/submission_tables.py) is imported directly because running it as a script rewrites CSVs.

| Notebook | Expected checks |
|---|---|
| [LAGRANGE](../notebooks/part1_lagrange.ipynb) | Five [official rows](PART_1.csv), 50 distinct jobs. Separate controls, tomography and matched witness comparison. GHZ drawings replay archived instructions. Cluster drawings reproduce depth, CZ count and wiring on a simulated star, but their gate hashes differ from the manifest. The scores use archived counts. |
| [Resonance](../notebooks/part2_resonance.ipynb) | Ten [official rows](PART_2.csv), 90 distinct jobs. Four GHZ targets share ten jobs. The failed fixed-setting tests and the eleven [supplemental rows](final_review/confirmation_runs.csv) are audited separately. |

Inspect `series` in either notebook for job identifiers. See the [experiment index](../docs/EXPERIMENT_INDEX.md) for missing records, pilot inclusion and historical studies. The [tomography confirmation](../notebooks/ghz5_tomography_confirmation.ipynb) provides the detailed paired analysis.

## Optional offline checks

```bash
python -m pytest -q tests/test_submission_tables.py tests/test_cluster5_audit.py \
  tests/test_ghz5_mermin.py tests/test_tomography_series.py tests/test_qb5.py
python -m src.final_cluster_audit
```
