"""Two-setting GME score for a linear cluster. See docs/research/CLUSTER_PACKING.md."""
from dataclasses import dataclass
from math import log, sqrt

from src.cluster_diagnostics import syndromes
from src.ghz_witness import _normalise_counts


def packing(failed):
    """Maximum number of failed centers with disjoint closed neighborhoods."""
    last, k = -3, 0
    for i in sorted(failed):
        if i - last >= 3:
            k += 1
            last = i
    return k


def weight(k):
    """Payoff for one color, including every shot."""
    if k == 0:
        return 1.0
    return ((1 << (k - 1)) - 1) / ((1 << k) - 1)


@dataclass(frozen=True)
class PackingScore:
    shots: tuple[int, int]
    histograms: tuple[dict, dict]
    score: float
    lower95: float


def evaluate(even_counts, odd_counts, n, *, half_credit=False):
    """GME threshold 1/2. This score is not a fidelity estimate."""
    if type(n) is not int or n < 2:
        raise ValueError("Invalid path size")
    histograms, sizes = [], []
    value = -1.0
    for color, counts in enumerate((even_counts, odd_counts)):
        clean, size = _normalise_counts(counts, n)
        hist = {}
        for failed, count in syndromes(clean, n, color).items():
            k = packing(failed)
            hist[k] = hist.get(k, 0) + count
        value += sum((0.5 if half_credit and k >= 2 else weight(k)) * count
                     for k, count in hist.items()) / size
        histograms.append(hist)
        sizes.append(size)
    penalty = sqrt(log(20)/2 * sum(1/s for s in sizes))
    return PackingScore(tuple(sizes), tuple(histograms), value, value-penalty)
