"""Focused offline checks of the frozen GHZ-13 hardware handoff."""

import json

import pytest
from iqm.qiskit_iqm import IQMFakeGarnet
from qiskit import qpy

from src.ghz13_modular_handoff import (
    ORDER, OUTPUT, check_against_frozen, unequal_shot_batches,
)
from src.ghz_bekzhan_witness import native_circuit_fingerprint


def test_offline_roundoff_check_rejects_changed_operations():
    from qiskit import QuantumCircuit
    from src.ghz13_modular_handoff import _same_native_operations
    def circuit(angle, target):
        c = QuantumCircuit(2)
        c.r(angle, 0, target)
        return c
    original = circuit(1., 0)
    assert _same_native_operations(original, circuit(1.+2e-16, 0))
    assert not _same_native_operations(original, circuit(1.+1e-9, 0))
    assert not _same_native_operations(original, circuit(1., 1))


def test_frozen_circuits_and_unequal_batches(monkeypatch):
    backend = IQMFakeGarnet()
    monkeypatch.setattr(backend, "run", lambda *a, **k: pytest.fail("QPU run was called"))
    frozen = json.loads((OUTPUT / "ghz13_modular_handoff.json").read_text())
    validated, current = check_against_frozen(backend, frozen)
    with (OUTPUT / frozen["qpy_file"]).open("rb") as handle:
        circuits = qpy.load(handle)
    assert len(circuits) == 14
    assert len(validated) == 14
    batches = unequal_shot_batches(validated, current)
    assert [(len(circuits), shots) for circuits, shots in batches] == [(1, 2732), (13, 420)]
    assert [c.name for c in circuits] == list(ORDER)
    assert sum(entry["shots"] for entry in frozen["settings"]) == 8192
    assert frozen["submission_batches"] == [
        {"settings": ["Z"], "shots_per_circuit": 2732},
        {"settings": list(ORDER[1:]), "shots_per_circuit": 420},
    ]
    assert all(native_circuit_fingerprint(circuit, backend, 13) == entry["native_circuit_sha256"]
               for circuit, entry in zip(circuits, frozen["settings"], strict=True))
    assert current["confidence"]["penalty"] == pytest.approx(0.020283029129788226)
    assert all(entry["native_cz"] == 12 and entry["swaps"] == 0
               for entry in frozen["settings"])


def test_mismatched_fingerprint_aborts(monkeypatch):
    backend = IQMFakeGarnet()
    monkeypatch.setattr(backend, "run", lambda *a, **k: pytest.fail("QPU run was called"))
    frozen = json.loads((OUTPUT / "ghz13_modular_handoff.json").read_text())
    frozen["settings"][3]["native_circuit_sha256"] = "wrong"
    with pytest.raises(ValueError, match="E2 native_circuit_sha256"):
        check_against_frozen(backend, frozen)
