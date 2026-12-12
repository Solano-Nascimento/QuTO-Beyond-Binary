"""Offline confirmation safety tests."""
from unittest.mock import Mock
import pytest
from src.cluster_confirm import audit, execute, protocol, summarize


def test_ten_distinct_jobs(tmp_path):
    backend = Mock()
    ref = protocol()
    jobs = []
    for i in range(10):
        job = Mock()
        job.job_id.return_value = str(i)
        result = job.result.return_value
        result.results = [Mock(calibration_set_id=ref["snapshot"])]*2
        result.get_counts.return_value = [{"0"*20:4096}]*2
        jobs.append(job)
    backend.run.side_effect = jobs
    with pytest.raises(RuntimeError):
        execute(backend, [1,2], ref, tmp_path)
    backend.run.assert_not_called()
    report = execute(backend, [1,2], ref, tmp_path, approved=True)
    assert report["mean"] == 1 and report["margin"] is None
    assert len(audit(tmp_path, ref)) == 10
    assert backend.run.call_count == 10
    (tmp_path/"run_05"/"failure.json").touch()
    with pytest.raises(RuntimeError):
        execute(backend, [1,2], ref, tmp_path, approved=True)
    assert backend.run.call_count == 10


def test_incomplete_and_duplicate(tmp_path):
    with pytest.raises(ValueError):
        summarize([.6]*9)
    ref = protocol()
    backend = Mock()
    job = backend.run.return_value
    job.job_id.return_value = "same"
    result = job.result.return_value
    result.results = [Mock(calibration_set_id=ref["snapshot"])]*2
    result.get_counts.return_value = [{"0"*20:4096}]*2
    with pytest.raises(ValueError, match="Duplicate"):
        execute(backend, [1,2], ref, tmp_path, approved=True)
    assert backend.run.call_count == 2
