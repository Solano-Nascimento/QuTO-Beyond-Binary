from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from iqm.iqm_client import CircuitJobDefinition
from iqm.pulse import Circuit, CircuitOperation

from src import cluster21_fresh as f
from src.emerald_metrics import CAL


def test_fresh(tmp_path, monkeypatch):
    monkeypatch.setattr(f, "ROOT", tmp_path)
    monkeypatch.setattr(f, "SERIES", tmp_path / "unused_mock_series")
    backend = Mock()
    backend.name = "emerald"
    backend.max_circuits = 100
    path = f.layouts()[1]
    arch = backend.client.get_dynamic_quantum_architecture.return_value
    arch.calibration_set_id = f.SNAPSHOT
    arch.gates = {"cz": SimpleNamespace(loci=list(zip(path, path[1:])))}
    ref = f.read(f.MANIFEST)
    part = {k: ref[k] for k in ("layout", "settings", "preparation_sha256", "cz_order")}
    native = [Circuit(name=c["name"], instructions=tuple(CircuitOperation(**op)
              for op in c["instructions"]), metadata=c.get("metadata"))
              for c in f.read(f.MANIFEST.with_suffix(".native.json"))]
    definition = CircuitJobDefinition(circuits=native, calibration_set_id=f.SNAPSHOT, shots=4096)
    backend.create_circuit_job_definition.return_value = definition
    with patch.object(f, "prepare", return_value=(native, part)):
        plan = f.preflight(backend)
        assert plan["total_shots"] == 81920 and plan["historical_runs_included"] == 0
        assert plan["penalty95"] == pytest.approx(.00855207547673746)
        assert len(set(plan["native_sha256"])) == 2
        arch.calibration_set_id = CAL
        with pytest.raises(ValueError):
            f.preflight(backend)
        arch.calibration_set_id = f.SNAPSHOT
        backend.create_circuit_job_definition.return_value = CircuitJobDefinition(
            circuits=native[::-1], calibration_set_id=f.SNAPSHOT, shots=4096)
        with pytest.raises(ValueError, match="native operations"):
            f.preflight(backend)
        arch.gates["cz"].loci.pop()
        with pytest.raises(ValueError, match="Missing"):
            f.preflight(backend)
    backend.client.submit_circuit_job.assert_not_called()
