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
