"""Verify syndrome indexing, matched support, and exact readout predictions."""
from itertools import product

import pytest

from src.cluster_diagnostics import (ideal_readout_pass, load_data, readout_only,
                                     support, syndromes)
from src.cluster_two import estimate


@pytest.mark.parametrize("color", [0, 1])
@pytest.mark.parametrize("n", [4, 5])
def test_joint_against_full_enumeration(n, color):
    channels = [(0.01*(i+1), 0.03*(i+1)) for i in range(n)]
    x = range(color, n, 2)
    z = range(1-color, n, 2)
    probability = 0
    for bits in product(range(2), repeat=len(z)):
        ideal = [0]*n
        ideal[z.start::2] = bits
        for i in x:
            ideal[i] = sum(ideal[j] for j in (i-1, i+1) if 0 <= j < n) % 2
        for flips in product(range(2), repeat=n):
            observed = [a ^ b for a, b in zip(ideal, flips)]
            if any(sum(observed[max(i-1, 0):i+2]) % 2 for i in x):
                continue
            weight = 1 / 2**len(z)
            for i, flip in enumerate(flips):
                err = channels[i][ideal[i]]
                weight *= err if flip else 1-err
            probability += weight
    assert ideal_readout_pass(channels, color) == pytest.approx(probability)


def test_syndrome_overlap_and_asymmetry():
    assert syndromes({"00010": 3}, 5, 0) == {frozenset([0, 2]): 3}
    assert syndromes({"00010": 3}, 5, 1) == {frozenset([1]): 3}
    assert readout_only([(0, 1)]*3) == 0
    assert readout_only([(0.1, 0.1)]*2) == pytest.approx(0.18)
    with pytest.raises(ValueError):
        syndromes({"0x": 1}, 2, 0)


def test_archived_support_and_pass_rates():
    paths, pooled = load_data("b578d9a8-71ee-43aa-84aa-603f88a4775f")
    shared = set.intersection(*({support(paths[n], i) for i in range(n)} for n in (22, 24)))
    assert len(shared) == 19
    for n, pair in pooled.items():
        result = estimate(*pair, n)
        for c, counts in enumerate(pair):
            hist = syndromes(counts, n, c)
            assert hist[frozenset()]/hist.total() == result.probabilities[c]
