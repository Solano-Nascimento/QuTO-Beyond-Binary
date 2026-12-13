"""Offline tests for the Garnet same-job readout plan."""

from src.hardware.readout_garnet import plan, readout_patterns, reference_circuits


def test_garnet_readout_plan_is_batched_and_balanced():
    plan_data = plan(n=15, shots_per_circuit=2048)
    assert plan_data["circuits"] == 8
    assert plan_data["reference_circuits"] == 6
    assert plan_data["witness_circuits"] == 2
    assert plan_data["total_shots"] == 16384
    assert plan_data["processed_row_requires_same_calibration"]
    assert plan_data["submission"] == "disabled"


def test_garnet_reference_patterns_and_circuits():
    patterns = readout_patterns(15)
    circuits = reference_circuits(15)
    assert len(patterns) == 6
    assert all(len(row["logical_bits"]) == 15 for row in patterns)
    assert len(circuits) == 6
    assert all(circuit.num_qubits == 15 and circuit.num_clbits == 15 for circuit in circuits)
