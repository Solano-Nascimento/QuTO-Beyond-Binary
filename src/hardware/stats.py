import csv, os
import numpy as np

COLUMNS_PART1 = ["State type", "Method", "Result (entanglement)",
                 "Threshold (to prove entanglement)", "Error bar",
                 "Margin", "Raw / processed", "optimizations"]
COLUMNS_PART2 = ["State type", "Method", "Result (entanglement)",
                 "Threshold (to prove entanglement)", "Std-dev",
                 "Margin", "Raw / processed", "Link to notebook"]

def summarize(values, threshold, above=True):
    """values — результат witness для каждого запуска (10+ чисел).
    above=True, если запутанность доказана при result > threshold."""
    values = np.array(values, dtype=float)
    mean = float(values.mean())
    std = float(values.std(ddof=1))
    margin = (mean - threshold) / std if above else (threshold - mean) / std
    return {"mean": mean, "std": std, "margin": margin, "n_runs": len(values)}

def append_row(path, part, state, method, values, threshold,
               above=True, kind="raw", extra=""):
    """Считает статистику и дописывает строку в CSV.
    part=1 → колонки Part 1, part=2 → колонки Part 2.
    extra: для Part 1 — описание оптимизаций, для Part 2 — ссылка на ноутбук."""
    s = summarize(values, threshold, above)
    cols = COLUMNS_PART1 if part == 1 else COLUMNS_PART2
    row = dict(zip(cols, [state, method, round(s["mean"], 4), threshold,
                          round(s["std"], 4), round(s["margin"], 2), kind, extra]))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow(row)
    print(f"{state}: mean={s['mean']:.4f}, std={s['std']:.4f}, "
          f"margin={s['margin']:.2f} ({s['n_runs']} runs) → {path}")
    return s