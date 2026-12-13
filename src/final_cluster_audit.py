"""Independent recount of the new Part 2 confirmation series and 22-site pilot and confirmation."""
from pathlib import Path
import json
from math import sqrt, log
from statistics import mean, stdev
from collections import Counter

ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p/"results/raw").is_dir())
RAW = ROOT/"results/raw"
GARNET = RAW/"garnet_confirm_cluster12_20261213-101407"
EMERALD = RAW/"emerald_screen_grids_v1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_counts(h, n, shots):
    assert sum(h.values()) == shots
    assert all(len(s)==n and set(s)<=set("01") and type(v)==int and v>=0 for s,v in h.items())


def score_pair(pair, shape=None, target=0):
    """For a path use half credit. For a grid use the original two-color bound."""
    n = 12 if shape is None else shape[0]*shape[1]
    cols = n if shape is None else shape[1]
    expected = {4*j+b for j in range(3) if target & (1<<j) for b in (0,1)}
    checks = [[],[]]
    for i in range(n):
        r,c = divmod(i,cols)
        support = [j for j in range(n) if abs(j//cols-r)+abs(j%cols-c)<=1]
        checks[(r+c)%2].append((i,sum(1<<j for j in support)))
    value = -1.
    assert len(pair)==2
    for settings,h in zip(checks,pair):
        check_counts(h,n,4096)
        for bits,count in h.items():
            x = int(bits,2)
            failed = [i for i,m in settings if ((x&m).bit_count()%2) != (i in expected)]
            credit = 1 if not failed else .5 if shape is None and failed[-1]-failed[0]>=3 else 0
            value += count*credit/4096
    return value


def confirmations():
    series = {}
    seen = {read(RAW/"garnet_cluster12_family_20261213-100109/manifest.json")["jobs"][0]["job_id"],
            read(RAW/"emerald_screen_scale_v1/job_000/job.json")["job_id"]}
    g = read(GARNET/"manifest.json")
    e = read(EMERALD/"manifest.json")
    assert len(g["jobs"])==len(e["batches"])==10
    assert g["settings"]==read(RAW/"garnet_cluster12_family_20261213-100109/manifest.json")["settings"]
    assert e["rows"]==read(RAW/"emerald_screen_scale_v1/manifest.json")["rows"][-4:]
    for i in range(10):
        job = g["jobs"][i]
        a = read(GARNET/f"job_{i:03d}_rep{i:02d}.json")
        assert a["job_id"]==job["job_id"] and job["status"]=="collected" and a["rep"]==i
        assert [r["label"] for r in a["results"]]==[f"graph_{j:03b}_{c}" for j in range(8) for c in (0,1)]
        assert [r["setting"] for r in a["results"]]==list(range(16))
        run = EMERALD/f"job_{i:03d}"
        b = read(run/"raw.json")
        assert b["job_id"]==read(run/"job.json")["job_id"]
        assert b["calibration_ids"]==[e["calibration"]]*4 and len(b["counts"])==4
        assert b["names"]==["grid3x3_0","grid3x3_1","grid2x5_0","grid2x5_1"]
        for uid in (a["job_id"], b["job_id"]):
            assert uid and uid not in seen
            seen.add(uid)
        for j in range(8):
            pair = [r["counts"] for r in a["results"][2*j:2*j+2]]
            value = score_pair(pair,target=j)
            series.setdefault(f"Cluster-12 basis {j:03b}",[]).append(value)
        for j,shape in enumerate(((3,3),(2,5))):
            value = score_pair(b["counts"][2*j:2*j+2],shape)
            series.setdefault(f"Grid {shape[0]}x{shape[1]}",[]).append(value)
    stats = []
    for j,(label,values) in enumerate(series.items()):
        avg, sd = mean(values), stdev(values)
        lower = avg-sqrt(log((8 if j<8 else 2)/.05)/40960)
        saved = (read(GARNET/"scores.json")["scores"][j] if j<8 else
                 read(EMERALD/"scores.json")[label.lower().replace(" ","")])
        assert all(abs(saved[k]-v)<1e-10 for k,v in (("mean",avg),("sd",sd),("simultaneous_lower",lower)))
        stats.append(dict(target=label,mean=avg,sd=sd,margin=(avg-.5)/sd,lower=lower,runs=values))
    return stats,seen


def random_pilot(seen, *, confirmation=False):
    """Independent signed Pauli recount. Each mask contributes one bounded draw."""
    folder = RAW/("emerald_screen_confirm22_v1" if confirmation else "emerald_screen_random22_v1")
    jobs,width = (10,96) if confirmation else (16,64)
    m = read(folder/"manifest.json")
    values = []
    assert len(m["rows"])==jobs*width and len(m["batches"])==jobs
    for i in range(jobs):
        run = folder/f"job_{i:03d}"
        d = read(run/"raw.json")
        uid = read(run/"job.json")["job_id"]
        assert d["job_id"]==uid and uid not in seen and len(d["counts"])==width
        seen.add(uid)
        assert d["calibration_ids"]==[m["calibration"]]*width
        assert d["names"]==[f"draw_{j}" for j in range(width*i,width*(i+1))]
        for h in d["counts"]:
            info = m["rows"][len(values)]["info"]
            check_counts(h,22,8)
            x = info["mask"]
            z = ((x<<1) ^ (x>>1)) & ((1<<22)-1)
            phase = (-1)**((x & (x>>1)).bit_count() + (x&z).bit_count()//2)
            assert phase==info["sign"]
            values.append(phase*sum(v*(-1)**((int(s,2)&(x|z)).bit_count()) for s,v in h.items())/8)
    mu = mean(values)
    lower = mu-sqrt(2*log(20)/len(values))
    assert abs(lower-read(folder/"scores.json")["lower"])<1e-10
    if confirmation:
        runs = [mean(values[i:i+width]) for i in range(0,len(values),width)]
        sd = stdev(runs)
        saved = read(folder/"scores.json")
        assert runs == saved["runs"] and mu == saved["score"] and sd == saved["sd"]
        assert saved["passed"] == (lower>.5)
        return dict(target="Cluster-22",mean=mu,sd=sd,margin=(mu-.5)/sd,lower=lower,runs=runs)
    return mu,lower


if __name__=="__main__":
    stats,seen = confirmations()
    for r in stats:
        print(r["target"],round(r["mean"],6),round(r["sd"],6),round(r["lower"],6))
    print("22-site pilot",random_pilot(seen))
    print("22-site confirmation",random_pilot(seen,confirmation=True))
