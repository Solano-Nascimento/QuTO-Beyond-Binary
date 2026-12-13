import numpy as np
import pytest
from qiskit.quantum_info import Statevector

from src.hardware.cluster_family import K, SHOTS, mask, metrics, state, summarize


def test_family():
    vectors = np.array([Statevector(state(i)).data for i in range(K)])
    assert np.allclose(vectors.conj() @ vectors.T, np.eye(K))
    hist = []
    for t in range(K):
        pair = [{format(mask(t) & m, "012b"): SHOTS} for m in (0x555, 0xaaa)]
        hist.extend(pair)
        for u in range(K):
            row = metrics(pair, u)
            if t == u:
                assert row["half"] == row["original"] == 1
            else:
                assert row["half"] <= 0
    report = summarize(hist)
    assert report["accuracy_by_color"] == [1, 1]
    assert report["passed"] == K
    with pytest.raises(ValueError):
        summarize(hist[:-1])
    with pytest.raises(ValueError):
        summarize([{"0"*12: 1}] + hist[1:])
