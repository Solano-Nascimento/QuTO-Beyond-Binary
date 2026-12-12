import csv, os
import numpy as np

# Exact headers from the organizers' README
COLUMNS_PART1 = ["State type", "Method", "Result (entanglement)",
                 "Threshold (to prove entanglement)",
                 "Error bar (of different runs for your result)",
                 "Margin", "Raw / processed", "optimizations"]
COLUMNS_PART2 = ["State type", "Method", "Result (entanglement)",
                 "Threshold (to prove entanglement)",
                 "Std-dev (of different runs for your result, atleast 10)",
                 "Margin", "Raw / processed", "Link to notebook"]


def summarize(values, threshold=0.5, above=True):
    """One witness score per complete independent repetition.
    Sample SD (ddof=1). Margin undefined if SD == 0 or fewer than 2 runs."""
    values = np.asarray(values, dtype=float)
    n = len(values)
    mean = float(values.mean())
    std = float(values.std(ddof=1)) if n >= 2 else float("nan")
    if not np.isfinite(std) or std == 0:
        margin = None
    else:
        margin = (mean - threshold) / std if above else (threshold - mean) / std
    return {"mean": mean, "std": std, "margin": margin, "n_runs": n}


def append_row(path, part, state, method, values, threshold=0.5,
               above=True, kind="raw", extra=""):
    """kind must be 'raw' or 'processed'. Processed rows go in separate lines."""
    assert kind in ("raw", "processed")
    s = summarize(values, threshold, above)
    if s["n_runs"] < 10:
        print(f"WARNING: only {s['n_runs']} runs; the rules require at least 10.")
    cols = COLUMNS_PART1 if part == 1 else COLUMNS_PART2
    margin = "undefined" if s["margin"] is None else round(s["margin"], 2)
    row = dict(zip(cols, [state, method, round(s["mean"], 6), threshold,
                          round(s["std"], 6), margin, kind, extra]))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow(row)
    print(f"{state} [{kind}]: mean={s['mean']:.4f}, std={s['std']:.4f}, "
          f"margin={margin} ({s['n_runs']} runs) -> {path}")
    return s