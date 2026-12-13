from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest.mock import Mock
from uuid import uuid4

import pytest

from src import cluster21_runner as r


@pytest.fixture
def device(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "SERIES", tmp_path/"fresh")
    b = Mock()
    b.name = "emerald"
    b.client.get_dynamic_quantum_architecture.return_value.calibration_set_id = r.SNAPSHOT
    b.seconds = 7
    b.bits = 21
    jobs = {}

    def submit(definition):
        uid = str(uuid4())
        start = datetime.now(timezone.utc)
        events = [NS(status="execution_started", timestamp=start),
                  NS(status="execution_ended", timestamp=start+timedelta(seconds=b.seconds))]
        tracker = NS(job_id=uid, payload=lambda: definition, job_data=NS(timeline=events))
        result = NS(job_id=uid, success=True, get_counts=lambda: [{"1"*getattr(b, "bits", 21):4096}]*2,
                    results=[NS(header={"name":c.name}, calibration_set_id=r.SNAPSHOT)
                             for c in definition.circuits])
        jobs[uid] = NS(job_id=lambda:uid, result=Mock(return_value=result), _job_tracker=tracker)
        return tracker

    b.client.submit_circuit_job.side_effect = submit
    b.retrieve_job.side_effect = jobs.__getitem__
    monkeypatch.setattr(r, "IQMJob", lambda backend, tracker: jobs[tracker.job_id])
    return b


def start(b, completed=0):
    return r.execute(b, approval=r.APPROVAL, dashboard_clear=True, completed=completed)


def test_ten_unfavorable(device):
    state = start(device)
    assert len(set(state["job_ids"])) == 10
    assert not state["statistics"]["half_credit"]["passed"]
    assert state == r.audit()
    with pytest.raises(RuntimeError):
        start(device)
    assert device.client.submit_circuit_job.call_count == 10


def test_recovery(device, monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(r, "collect", Mock(side_effect=TimeoutError))
        with pytest.raises(TimeoutError):
            start(device)
    with pytest.raises(RuntimeError, match="pending"):
        start(device, 1)
    assert len(r.audit(recover_backend=device)["rows"]) == 1
    assert device.client.submit_circuit_job.call_count == 1
    assert len(start(device, 1)["rows"]) == 10
    assert device.client.submit_circuit_job.call_count == 10


def test_ambiguous(device):
    device.client.submit_circuit_job.side_effect = TimeoutError
    with pytest.raises(TimeoutError):
        start(device)
    with pytest.raises(RuntimeError, match="Ambiguous"):
        start(device)
    assert device.client.submit_circuit_job.call_count == 1


def test_guards(device):
    with pytest.raises(PermissionError):
        r.execute(device, approval=r.APPROVAL)
    with pytest.raises(PermissionError):
        r.execute(device, dashboard_clear=True)
    device.client.get_dynamic_quantum_architecture.return_value.calibration_set_id = uuid4()
    with pytest.raises(ValueError):
        start(device)
    device.client.submit_circuit_job.assert_not_called()


def test_expensive(device):
    device.seconds = 11
    with pytest.raises(RuntimeError, match="available balance"):
        start(device)
    assert device.client.submit_circuit_job.call_count == 1
    assert r.audit()["estimated_credits"] == [8.25]


def test_sdk_roundtrip():
    from iqm.iqm_client import CircuitJobDefinition
    plan, definition = r.frozen()
    r.verify(CircuitJobDefinition.model_validate_json(definition.model_dump_json()), plan)


def test_authorized_above_estimate(device):
    device.seconds = 12
    state = r.execute(device, approval=r.APPROVAL, dashboard_clear=True, available=120)
    assert sum(state["estimated_credits"]) == 90
    assert device.client.submit_circuit_job.call_count == 10


def test_qb8(device, monkeypatch, tmp_path):
    monkeypatch.setattr(r, "SERIES22", tmp_path/"qb8")
    device.bits = 22
    state = r.execute(device, approval=r.APPROVAL22, dashboard_clear=True, qb8=True)
    assert len(state["job_ids"]) == 10
    assert not r.SERIES.exists()
    assert state == r.audit(qb8=True)
    with pytest.raises(RuntimeError):
        r.execute(device, approval=r.APPROVAL22, dashboard_clear=True, qb8=True)
    assert device.client.submit_circuit_job.call_count == 10
