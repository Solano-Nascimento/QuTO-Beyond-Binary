"""Offline test for the orthogonal GHZ Garnet preflight."""

from src.hardware.ghz_orthogonal_garnet import build_settings


def test_four_target_plan_has_one_batched_job_shape():
    plan = build_settings(n=10)
    assert plan["targets"] == ["plus", "minus", "flipped_plus", "flipped_minus"]
    assert plan["circuits"] == 8
    assert plan["jobs"] == 10
    assert plan["total_shots"] == 81920
    assert set(plan["routing_cz"]) == {0}
    assert plan["submission"] == "disabled"


def test_archived_target_signs_and_populations():
    from src.ghz_orthogonal_series import audit, ROOT_DIR, read
    result = audit()
    assert len(set(result["job_ids"])) == 10
    for i in range(10):
        hist = read(ROOT_DIR/"ghz10"/f"run_{i+1:02}"/"raw.json")["counts"]
        for j,key in enumerate(("plus","minus","flipped_plus","flipped_minus")):
            z,x = hist[2*j:2*j+2]
            endpoints = {j//2,1023-(j//2)}
            hits = sum(v for k,v in z.items() if int(k,2) in endpoints)
            hits += sum(v for k,v in x.items() if k.count("1")%2 == j%2)
            assert result["stats"][key]["scores"][i] == hits/1024-1
            assert result["stats"][key]["lower95"] > .5
