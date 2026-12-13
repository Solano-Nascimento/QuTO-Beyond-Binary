from src.cluster_emerald_readout import (
    batched_job_plan,
    live_batch_summary,
    offline_execute,
    prepare_batch,
    plan,
    reference_circuits,
    reference_patterns,
)
from iqm.qiskit_iqm import IQMFakeAphrodite


def test_reference_plan_is_fixed_and_balanced():
    plan_data = plan()
    assert plan_data["target"] == 22
    assert len(plan_data["layout_logical_order"]) == 22
    assert len(plan_data["patterns"]) == 6
    assert plan_data["fitting_patterns"] == ["0000_fit", "1111_fit"]
    assert plan_data["held_out_patterns"] == [
        "0101_validate", "1010_validate", "0011_validate", "1100_validate",
    ]
    assert plan_data["reference_shots"] == 24576
    assert plan_data["witness_shots"] == 8192
    assert plan_data["total_shots"] == 32768
    assert plan_data["submission"] == "disabled"


def test_reference_patterns_and_circuits():
    patterns = reference_patterns(22)
    assert all(len(row["logical_bits"]) == 22 for row in patterns)
    assert patterns[0]["logical_bits"] == "0" * 22
    assert patterns[1]["logical_bits"] == "1" * 22
    circuits = reference_circuits(22)
    assert len(circuits) == 6
    assert all(circuit.num_qubits == 22 and circuit.num_clbits == 22 for circuit in circuits)


def test_offline_reference_execution_is_no_submission():
    plan_data = plan()
    result = offline_execute(plan_data)
    assert result["submission"] == "not performed"
    assert len(result["reference_patterns"]) == 6
    assert all(row["returned_shots"] == 4096 for row in result["reference_patterns"])
    assert result["witness_score"] == 1


def test_batched_cluster22_job_is_queue_efficient():
    batch = batched_job_plan()
    assert batch["job_count"] == 1
    assert len(batch["reference_circuits"]) == 6
    assert len(batch["witness_circuits"]) == 2
    assert len(batch["circuits"]) == 8
    assert batch["shots_per_circuit"] == 4096
    assert batch["total_shots"] == 32768
    assert batch["submission"] == "disabled"


def test_native_batched_cluster22_preflight():
    backend = IQMFakeAphrodite()
    backend.run = lambda *args, **kwargs: (_ for _ in ()).throw(
        AssertionError("unexpected submission")
    )
    circuits, batch = prepare_batch(backend)
    assert len(circuits) == 8
    assert batch["shots_per_circuit"] == 4096
    assert batch["total_shots"] == 32768
    assert batch["layout_logical_order"][0] == "QB24"
    assert sum(c.count_ops().get("cz", 0) for c in circuits) == 42


def test_batched_live_result_summary():
    summary = live_batch_summary(
        "results/raw/cluster/182b04afb7c5406b8e17fd262341673b"
    )
    assert summary["job_id"] == "01a26d2d-1be5-730c-8dd8-489f987e2fe6"
    assert summary["witness_score"] == 0.42138671875
    assert summary["one_sided_95pct_lower"] == 0.39434268152183927
    assert summary["certified_genuine_entanglement"] is False
    assert len(summary["reference_patterns"]) == 6
