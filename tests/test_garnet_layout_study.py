"""Offline layout ranking tests for Garnet cluster paths."""

from src.hardware.garnet_layout_study import beam_paths, compile_layout
from src.hardware.preflight import load_edge_benchmark, mock_garnet
from src.hardware.garnet_study import build, MODES
from src.hardware.runner_v2 import submit_and_collect
from types import SimpleNamespace
from unittest.mock import Mock


def test_existing_confirmed_layouts_have_native_preparation():
    agreement = load_edge_benchmark()
    backend = mock_garnet(agreement)

    confirm15 = (17, 18, 14, 9, 8, 13, 12, 7, 2, 3, 0, 1, 4, 5, 10)
    confirm16 = confirm15 + (15,)

    confirm15_row = compile_layout(confirm15, backend)
    confirm16_row = compile_layout(confirm16, backend)

    assert confirm15_row.cz == 14
    assert confirm16_row.cz == 15
    assert confirm15_row.routing_cz == confirm16_row.routing_cz == 0
    assert confirm15_row.prep_hashes == confirm16_row.prep_hashes == 1


def test_layout_search_returns_connected_paths():
    agreement = load_edge_benchmark()
    for n in (14, 15, 16):
        paths = beam_paths(agreement, n, width=50)
        assert paths
        assert all(len(path) == n for path in paths)
        assert all(len(set(path)) == n for path in paths)


def test_scale15_16_17_is_one_six_circuit_mock_job():
    rows = build("scale15_16_17")
    assert len(rows) == 6
    assert [row["shots"] for row in rows] == [4096] * 6
    assert "scale15_16_17" in MODES


def test_submit_and_collect_saves_results_in_same_process(tmp_path):
    exp = {
        "backend": "garnet",
        "folder": str(tmp_path),
        "settings": [
            {"label": "s0", "shots": 32, "info": {}},
            {"label": "s1", "shots": 32, "info": {}},
        ],
        "jobs": [{"rep": 0, "shots": 32, "settings": [0, 1], "status": "planned"}],
    }
    result = Mock()
    result.success = True
    result.job_id = "mock-job"
    result.get_counts.return_value = [{"0": 32}, {"0": 32}]

    iqm_job = Mock()
    iqm_job.job_id.return_value = "mock-job"
    iqm_job.result.return_value = result
    backend = Mock()
    backend.run.return_value = iqm_job

    submitted = submit_and_collect(exp, [object(), object()], backend)

    assert submitted["jobs"][0]["status"] == "collected"
    collected = tmp_path / "job_000_rep00.json"
    assert collected.exists()
    assert len(__import__("json").loads(collected.read_text())["results"]) == 2
