"""Exhaustive small-system checks independent of the path contraction."""
from itertools import product
from math import prod

import numpy as np
import pytest

from src.cluster_readout import compatibility, envelope, inverse_pass, scenario


def passes(bits, color):
    return all(sum(bits[max(0, i-1):i+2]) % 2 == 0 for i in range(color, len(bits), 2))


@pytest.mark.parametrize("n", [2, 3, 4, 5])
@pytest.mark.parametrize("color", [0, 1])
def test_inverse_and_forward_for_every_input(n, color):
    channels = [(.01*(i+1), .07-.005*i) for i in range(n)]
    strings = list(product((0, 1), repeat=n))
    weights = [inverse_pass({"".join(map(str, y[::-1])): 1}, channels, color) for y in strings]
    for x in strings:
        for drift in (0., -.005, .005):
            rates = [channels[i][bit]+drift for i, bit in enumerate(x)]
            probs = [prod(r if a != b else 1-r for r, a, b in zip(rates, x, y))
                     for y in strings]
            true = passes(x, color)
            estimate = np.dot(probs, weights)
            bias = (prod(1+2*abs(drift)/(1-a-b) for a, b in channels)-1)/2
            assert abs(estimate-true) <= bias+1e-12
            u, t = envelope(channels, color, abs(drift))
            observed = sum(p for p, y in zip(probs, strings) if passes(y, color))
            assert observed <= (u if true else t)+1e-12


def test_no_noise_and_uncertainty():
    pair = [{"000": 90, "001": 10}, {"000": 80, "010": 20}]
    exact = scenario(pair, [(0., 0.)]*3, 0.)
    assert exact["inverse_score"] == pytest.approx(.7)
    assert exact["forward_lower"] == pytest.approx(exact["inverse_lower"])
    rates = [(.03, .04)]*3
    tight, loose = (scenario(pair, rates, eps) for eps in (0., .01))
    assert loose["forward_lower"] < tight["forward_lower"]
    assert loose["inverse_lower"] < tight["inverse_lower"]
    with pytest.raises(ValueError):
        scenario(pair, [(.5, .5)]*3, 0.)


def test_incompatible_channel_is_flagged_without_clipping():
    rates = [(.04, .04)]*3
    pair = [{"000": 4096}]*2
    assert inverse_pass(pair[0], rates, 0) > 1
    checks = list(compatibility(pair, rates, (0., .04)))
    assert all(r["inverse_failure"] < 0 for r in checks)
    assert checks[0]["minimum_failure"] == pytest.approx((1-.92**2)/2)
    assert checks[0]["lower_tail_p"] < 1e-10
    assert checks[1]["lower_tail_p"] == 1
    assert all(r["log_e"] > 10 if r["absolute_drift"] == 0 else r["log_e"] <= 0
               for r in checks)
