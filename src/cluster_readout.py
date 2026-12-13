"""Offline Emerald readout sensitivity. No hardware access or submission."""
import argparse
import csv
from math import log, prod, sqrt
from pathlib import Path

import numpy as np
from scipy.stats import binom

from src.cluster_diagnostics import ROOT, load_data
from src.cluster_emerald import profile
from src.cluster_two import estimate


def validate(channels):
    p = np.asarray(channels, dtype=float)
    if (p.ndim != 2 or p.shape[1] != 2 or len(p) < 2 or not np.isfinite(p).all()
            or np.any(p < 0) or np.any(p >= 0.5)):
        raise ValueError("Expected finite per-bit error pairs in [0, 0.5)")
    return p


def pass_weight(weights, color):
    """Contract independent, possibly signed bit weights with a color projector.

    weights[i, bit, sample] is in logical order. Missing neighbors are fixed to zero.
    """
    if color not in (0, 1):
        raise ValueError("Unknown basis")
    left = weights[0] if color else (1., 0.)
    for i in range(color, len(weights), 2):
        x0, x1 = weights[i]
        r0, r1 = weights[i+1] if i+1 < len(weights) else (1., 0.)
        a, b = left
        left = (r0*(a*x0+b*x1), r1*(a*x1+b*x0))
    return left[0]+left[1]


def inverse_pass(counts, channels, color):
    """Apply the tensor inverse directly to a histogram, without clipping."""
    p = validate(channels)
    n = len(p)
    if not counts or any(len(k) != n or set(k)-set("01") or type(v) is not int or v <= 0
                         for k, v in counts.items()):
        raise ValueError("Invalid histogram")
    observed = np.array([[int(b) for b in k[::-1]] for k in counts], dtype=float).T
    a, b = p.T
    one = (observed-a[:, None])/(1-a-b)[:, None]
    weights = pass_weight(np.stack((1-one, one), axis=1), color)
    return float(np.average(weights, weights=list(counts.values())))


def envelope(channels, color, eps):
    """Upper bounds U and T on observed pass for a valid and invalid true string."""
    p = validate(channels)
    if not 0 <= eps < 0.5 or np.any(p+eps >= 0.5):
        raise ValueError("Invalid absolute drift radius")
    low = np.maximum(0, p.min(axis=1)-eps)
    high = p.max(axis=1)+eps
    u = pass_weight(np.stack((1-low, low), axis=1), color)
    t = max((1-prod(1-2*v for v in high[max(i-1, 0):i+2]))/2
            for i in range(color, len(p), 2))
    if u <= t:
        raise ValueError("No useful separation under these assumptions")
    return float(u), float(t)


def scenario(pair, channels, eps, alpha=0.05):
    """Individual one-sided bounds, conditional on the specified assignment model."""
    p = validate(channels)
    if not 0 < alpha < 1:
        raise ValueError("Invalid tail probability")
    raw = estimate(*pair, len(p))
    corrected = [inverse_pass(counts, p, c) for c, counts in enumerate(pair)]
    width = prod(1+2*p.max(axis=1)/(1-p.sum(axis=1)))
    inv = sum(corrected)-1
    penalty = width*sqrt(log(1/alpha)*sum(1/s for s in raw.shots)/2)
    bias = prod(1+2*eps/(1-p.sum(axis=1)))-1
    forward, scale = -1., 0.
    for c, (prob, shots) in enumerate(zip(raw.probabilities, raw.shots)):
        u, t = envelope(p, c, eps)
        forward += (prob-t)/(u-t)
        scale += 1/(shots*(u-t)**2)
    return dict(raw=raw.score, inverse_even=corrected[0], inverse_odd=corrected[1],
                inverse_score=inv, inverse_penalty=penalty, inverse_bias_budget=bias,
                inverse_lower=inv-penalty-bias,
                forward_lower=forward-sqrt(log(1/alpha)*scale/2))


def compatibility(pair, channels, radii=(0., 0.001, 0.0025, 0.005, 0.01)):
    """Check local inverse failure means against the allowed channel bias."""
    p = validate(channels)
    for c, counts in enumerate(pair):
        y = np.array([[int(b) for b in k[::-1]] for k in counts], dtype=float).T
        freq = np.array(list(counts.values()))
        a, b = p.T
        sign = 1-2*(y-a[:, None])/(1-a-b)[:, None]
        for i in range(c, len(p), 2):
            s = slice(max(i-1, 0), i+2)
            failure = (1-sign[s].prod(axis=0))/2
            observed = int((y[s].sum(axis=0) % 2) @ freq)
            upper = (1+prod(1+2*p[s].max(axis=1)/(1-p[s].sum(axis=1))))/2
            fractions = np.array([.01, .025, .05, .1, .2, .4, .8])
            for eps in radii:
                # Even perfect input parity must fail at least this often.
                floor = (1-prod(1-2*v for v in np.maximum(0, p[s].min(axis=1)-eps)))/2
                p_value = binom.cdf(observed, int(freq.sum()), floor)
                bias = (prod(1+2*eps/(1-p[s].sum(axis=1)))-1)/2
                normalized = (failure+bias)/(upper+bias)
                logs = np.log1p(-fractions[:, None]*normalized) @ freq
                log_e = np.logaddexp.reduce(logs)-log(len(logs))
                yield dict(logical=i, absolute_drift=eps, inverse_failure=np.average(failure, weights=freq),
                           log_e=log_e, observed_failure=observed/int(freq.sum()),
                           minimum_failure=floor, lower_tail_p=p_value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "processed" / "cluster_diagnostics")
    args = parser.parse_args()
    calibration, nodes, _ = profile(args.snapshot)
    paths, pooled = load_data(calibration)
    rows, checks = [], []
    for n, path in paths.items():
        channels = [nodes[q][:2] for q in path]
        for row in compatibility(pooled[n], channels):
            checks.append(dict(n=n, center=path[row["logical"]], **row))
        for eps in (0., 0.001, 0.0025, 0.005, 0.01):
            rows.append(dict(n=n, absolute_drift=eps, **scenario(pooled[n], channels, eps)))
    args.out.mkdir(parents=True, exist_ok=True)
    for name, table in [("readout_scenarios", rows), ("readout_checks", checks)]:
        with (args.out / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=table[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)


if __name__ == "__main__":
    main()
