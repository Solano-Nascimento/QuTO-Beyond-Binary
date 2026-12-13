import pytest
from iqm.pulse import Circuit, CircuitOperation
from src import cluster22_matched as m


def test_frozen():
    plan = m.read(m.OUT/"plan.json")
    native = m.read(m.OUT/"native.json")
    assert m.digest(plan) == m.PLAN_HASH
    assert [m.digest(c) for c in native] == plan["native_sha256"]
    assert plan["native_sha256"][:2] == m.NATIVE
    for i,c in enumerate(native):
        path = plan["experiments"][i//2]["layout"]
        assert path[:21] == m.frozen()[0]["layout"]
        if i >= 2:
            assert path[21] == m.LABELS[i//2]
        circuit = Circuit(name=c["name"],instructions=tuple(CircuitOperation(**op) for op in c["instructions"]))
        assert m.layers(circuit,path) == 2
        assert plan["metadata"]["circuits"][i]["wiring_matches"]


def test_screen():
    assert m.select(dict(control=.5,QB15=.61,QB8=.6)) is None
    assert m.select(dict(control=.51,QB15=m.THRESHOLD,QB8=.49)) is None
    assert m.select(dict(control=.51,QB15=.52,QB8=.52)) == "QB8"
    assert m.select(dict(control=.51,QB15=.53,QB8=.52)) == "QB15"
    with pytest.raises(PermissionError):
        m.pilot(None)
    p = m.read(m.OUT/"plan.json")
    raw = dict(success=True,names=p["circuits"],calibration_ids=[p["snapshot"]]*6,
               counts=[{"0"*n:4096} for n in (21,21,22,22,22,22)])
    assert m.screen(raw,p)["selected"] == "QB8"
    with pytest.raises(ValueError):
        m.screen(dict(raw,names=raw["names"][::-1]),p)


def test_archived_screen_and_fresh_plan():
    import json
    plan = m.read(m.OUT/"plan.json")
    raw = m.read(m.RAW/"raw.json")
    assert json.loads(json.dumps(m.screen(raw,plan))) == m.read(m.RAW/"screen.json")
    jobs, fresh = m.confirmation()
    assert fresh == m.read(m.OUT/"confirmation.json")
    assert fresh["excluded_pilot"] == raw["job_id"]
    assert fresh["tip"] == "QB8" and len(jobs) == 10
    assert sum(job.shots*len(job.circuits) for job in jobs) == 81920
    assert all(job.calibration_set_id == m.SNAPSHOT for job in jobs)


def test_fresh_qb8_archive():
    from src.cluster21_runner import SERIES22, audit
    state = audit(qb8=True)
    assert state == m.read(SERIES22/"summary.json")
    assert len(set(state["job_ids"])) == 10
    assert not set(state["job_ids"]).intersection(
        m.read(f)["job_id"] for f in (m.ROOT/"results/raw").glob("cluster*/**/job.json")
        if SERIES22 not in f.parents)
    for i, row in enumerate(state["rows"], 1):
        raw = m.read(SERIES22/f"run_{i:02}/raw.json")
        perfect = partial = 0
        for color, hist in enumerate(raw["counts"]):
            for key, count in hist.items():
                bits = key[::-1]
                failed = [j for j in range(color, 22, 2)
                          if bits[max(0,j-1):j+2].count("1") % 2]
                if not failed:
                    perfect += count
                elif failed[-1] - failed[0] >= 3:
                    partial += count
        assert row["half_credit"]["score"] == (perfect+partial/2)/4096-1
        assert row["two_color"]["score"] == perfect/4096-1
