from math import isclose

import pytest
from qiskit_aer import AerSimulator

from src.emerald_screen import analyze, build, layouts
from src.hardware.emerald_screen import batches, audit, save
from src.hardware.cluster_family import PILOT, confirmation
from src.hardware.emerald_screen import read


def test_random_confirmation_independent_of_pilot():
    from src.final_cluster_audit import random_pilot
    seen = set()
    random_pilot(seen)
    stats = random_pilot(seen, confirmation=True)
    assert len(seen) == 26 and len(stats["runs"]) == 10
    assert len(batches("confirm22", 960)) == 10
    assert round(stats["lower"], 6) == 0.541572


def test_batches():
    assert [flag for flag,_,_ in batches("dd",4)] == [False,True,True,False]
    assert len(batches("grids",4)) == 10
    assert [i for _,a,b in batches("random22",1024) for i in range(a,b)] == list(range(1024))


def test_ideal():
    simulator = AerSimulator(method="stabilizer",max_parallel_threads=2)
    for mode in ("scale","ghz","dd","grids"):
        rows = build(mode,layouts())
        hist = simulator.run([r["circuit"] for r in rows],shots=256,seed_simulator=451).result().get_counts()
        summary = analyze(mode,rows,hist,256)
        assert all(r["score"]==1 for r in summary.values() if "score" in r)
        if mode=="ghz":
            assert all(isclose(v,1) for v in summary["readout"]["processed"].values())
            assert summary["model"][16]["held_out"]
        with pytest.raises(ValueError):
            analyze(mode,rows,hist[:-1],256)


def test_pilot_cannot_count_as_confirmation():
    if not PILOT.is_dir():
        pytest.skip("Pilot archive not present")
    pilot = read(PILOT/"manifest.json")
    pilot["jobs"] *= 10
    with pytest.raises(ValueError,match="duplicate"):
        confirmation(pilot,PILOT)


def test_no_resumption_after_uncertain_dispatch(tmp_path):
    rows = [{"label": str(i)} for i in range(128)]
    save(tmp_path/"manifest.json",dict(mode="random22",rows=rows,shots=8,
                                       batches=batches("random22",128),calibration="mock"))
    assert audit(tmp_path,partial=True)==0
    run = tmp_path/"job_000"
    run.mkdir()
    with pytest.raises(SystemExit):
        audit(tmp_path,partial=True)
    save(run/"intent.json",dict(dd=False))
    save(run/"job.json",dict(job_id="mock"))
    save(run/"raw.json",dict(job_id="mock",names=[str(i) for i in range(64)],
                              calibration_ids=["mock"]*64,counts=[{"00":8}]*64))
    assert audit(tmp_path,partial=True)==1


def test_neighbor_effects():
    rows = build("neighbors", layouts())
    counts = []
    for r in rows:
        bits = ["0"]*16
        bits[r["path"].index("QB26")] = "0" if r["pattern"]&4 else "1"
        counts.append({"".join(bits[::-1]):1024})
    effects = analyze("neighbors",rows,counts,1024)["one_minus_zero"]
    assert effects["QB34"]["blocks"]==[1,1]
    assert effects["QB25"]["mean"]==effects["QB18"]["mean"]==0
