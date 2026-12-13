"""Offline regression for the routed star and archived LAGRANGE counts."""
import json
import shutil
from statistics import mean

import numpy as np
import pytest
from qiskit import transpile
from qiskit.quantum_info import Statevector

from src.cluster import create_linear_cluster
from src.cluster_two import measurements
from src.cluster5_audit import audit, BATCHES, ROOT, SHOTS
from src.hardware.cluster5_lagrange import mock_star, settings_for


def test_routed_star_matches_ideal_logical_distributions():
    settings, pos = settings_for(2, [0, 1, 3, 4], SHOTS)
    backend = mock_star()
    for setting, ideal in zip(settings, measurements(create_linear_cluster(5))):
        native = transpile(setting["circuit"], backend, initial_layout=list(range(5)),
                           optimization_level=3, routing_method="none", seed_transpiler=0)
        assert native.count_ops()["cz"] == 6
        wiring = {native.find_bit(op.clbits[0]).index: native.find_bit(op.qubits[0]).index
                  for op in native.data if op.operation.name == "measure"}
        assert wiring == pos
        actual = Statevector(native.remove_final_measurements(inplace=False))
        target = Statevector(ideal.remove_final_measurements(inplace=False))
        np.testing.assert_allclose(actual.probabilities([wiring[i] for i in range(5)]),
                                   target.probabilities(), atol=1e-12, rtol=0)


def test_archived_scores_independent_parity_check():
    rows, bound = audit()
    assert len(rows) == 10
    for batch, i, _, even, odd, score, low in rows:
        path = ROOT / "raw" / batch / f"job_{i:03d}_rep{i:02d}.json"
        results = json.loads(path.read_text())["results"]
        # Generator supports in little-endian bit order, including both endpoints.
        for result, masks, p in zip(results, [(3, 14, 24), (7, 28)], [even, odd]):
            passed = sum(n for bits, n in result["counts"].items()
                         if all((int(bits, 2) & mask).bit_count() % 2 == 0 for mask in masks))
            assert passed / SHOTS == p
        assert score == even + odd - 1
        assert low > 0.5
    assert mean(row[-2] for row in rows) == pytest.approx(0.58359375)
    assert bound.lower95 == pytest.approx(0.5714992888743594)


def test_reject_changed_preparation(tmp_path):
    for batch in BATCHES:
        shutil.copytree(ROOT / "raw" / batch, tmp_path / batch)
    path = tmp_path / BATCHES[1] / "manifest.json"
    data = json.loads(path.read_text())
    data["settings"][0]["prep_hash"] = "changed"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Protocol changed"):
        audit(tmp_path)
