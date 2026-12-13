import csv
from types import SimpleNamespace

import pytest
from iqm.iqm_client import CircuitJobDefinition
from iqm.pulse import Circuit, CircuitOperation

from src.emerald_metrics import CAL, inspect_jobs, job_metadata, pulse_metadata, review_job
from src.submission_tables import ROOT, build, table


@pytest.mark.parametrize("part,count,total_jobs", [(1, 4, 40), (2, 10, 90)])
def test_submission_archive(part, count, total_jobs):
    series = build(part)
    if part == 1:
        # The paired timing study adds one independent arm to the four original rows.
        optimized, = [s for s in series if s["state"] == "GHZ-5 Mermin timing"]
        assert optimized["row"][2] == 11.875
        assert optimized["lower95"] == pytest.approx(11.738166792372201)
        count += 1
        total_jobs += 10
    assert len(series) == count
    assert len({uid for s in series for uid in s["job_ids"]}) == total_jobs
    with (ROOT / f"submission/PART_{part}.csv").open(encoding="utf-8", newline="") as f:
        assert list(csv.reader(f)) == [list(map(str, row)) for row in table(part, series)]
    assert all(len(s["scores"]) == 10 and s["lower95"] > s["row"][3] for s in series)
    if part == 2:
        for s in series:
            assert (ROOT / "notebooks" / s["row"][-1].split("/")[-1]).is_file()


def test_job_wiring_with_sdk_types():
    path = ["QB3", "QB1"]
    circuit = Circuit(name="test", instructions=tuple(
        CircuitOperation(name="measure", locus=(q,), args={"key": f"c_2_0_{i}"})
        for i, q in enumerate(path)))
    payload = CircuitJobDefinition(circuits=[circuit, circuit], shots=4096)
    report = job_metadata(payload, [path])
    assert report["heralding"] == "none"
    assert all(c["wiring_matches"] for c in report["circuits"])
    assert review_job(report) == []
    assert review_job(dict(report, shots=1, heralding="zeros")) == ["heralding", "shots"]
    assert not job_metadata(payload, [path[::-1]])["circuits"][0]["wiring_matches"]


def test_denied_metadata_is_redacted():
    def deny(uid):
        raise PermissionError("secret")
    report = inspect_jobs(SimpleNamespace(get_job=deny), {n: [] for n in (20, 22, 24)})
    assert len(report["jobs"]) == 11
    assert all(j["error"] == "PermissionError" for j in report["jobs"])
    assert "secret" not in str(report)


def test_original_project_keeps_lookup_and_payload_failures_distinct():
    class Original:
        def get_job(self, uid):
            def unavailable():
                raise LookupError("private")
            return SimpleNamespace(job_id=uid, payload=unavailable)

    report = inspect_jobs(Original(), {n: [] for n in (20, 22, 24)}, include_pulses=False)
    assert len(report["jobs"]) == 11
    assert all(review_job(j) == ["payload_lookup/LookupError"] for j in report["jobs"])
    assert "private" not in str(report)
    assert "pulse_error" not in report and "pulse_fields" not in report


def test_pulse_scope_and_units():
    fields = ["gates.cz.test.QB2__QB1.duration", "gates.cz.test.QB1__QB3.duration",
              "gates.measure.constant.QB1.integration_length", "gates.measure.constant.QB2.waveform"]
    obs = [SimpleNamespace(dut_field=f, invalid=False, value=1e-7, unit="s") for f in fields]
    data = SimpleNamespace(observation_set_id=CAL, invalid=False, observations=obs)
    client = SimpleNamespace(get_calibration_set=lambda uid: data)
    result = pulse_metadata(client, {2: ["QB1", "QB2"]})
    assert set(result) == {fields[0], fields[2]}
    assert result[fields[0]]["unit"] == "s"


def test_garnet_scaling_exclusions():
    from src.garnet_cluster_audit import audit
    from src.cluster21_runner import audit as emerald
    ids, stats = audit(15)
    other, negative = audit(16)
    screen, pilot = audit("screen")
    qb8 = emerald(qb8=True)
    assert len(set(ids + other + screen + qb8["job_ids"])) == 31
    assert stats["pooled_lower95"] == pytest.approx(.5182179440545126)
    assert negative["pooled_lower95"] < .5
    assert pilot["candidate17_half"]["lower"] < .5
    assert not qb8["statistics"]["half_credit"]["passed"]
    assert {s["state"] for s in build(2) if s["state"].startswith("Cluster")} == {
        "Cluster-15", "Cluster-20", "Cluster-21"}
