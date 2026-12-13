"""Build the offline review packet from frozen published tables and local returns."""
import csv
from statistics import mean
from src.final_cluster_audit import ROOT, RAW, confirmations, random_pilot, read

OUT=ROOT/"submission/final_review"


def write(name,rows):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


def main():
    stats,seen=confirmations()
    mu,lower=random_pilot(seen)
    with (OUT/"PART_2_published.csv").open(encoding="utf-8",newline="") as f:
        table=list(csv.reader(f))
    assert len(table)==11
    # All 21 rows are reproduced in the same merged Resonance notebook.
    url=table[1][-1]
    assert url.endswith("/notebooks/part2_resonance.ipynb")
    assert all(len(row)==8 and row[-1]==url for row in table[1:])
    stats.append(random_pilot(seen,confirmation=True))
    for i,r in enumerate(stats):
        method=("Half-credit graph-basis witness (IQM Garnet)" if i<8 else
                "Random signed stabilizers (IQM Emerald)" if i==10 else
                "Two-colour 2D cluster witness (IQM Emerald)")
        assert len(r["runs"])==10 and r["lower"]>.5
        table.append([r["target"],method,r["mean"],.5,r["sd"],r["margin"],"Raw",url])
    write("PART_2_candidate.csv",table)
    write("confirmation_runs.csv",[["Target",*[f"run_{i+1}" for i in range(10)],"Mean","Sample SD","Margin","95% lower"]]+
          [[r["target"],*r["runs"],r["mean"],r["sd"],r["margin"],r["lower"]] for r in stats])
    dd=read(RAW/"emerald_screen_dd_v1/scores.json")
    mer=read(RAW/"garnet_mermin678_20261213-104922/scores.json")
    near=read(RAW/"emerald_screen_neighbors_v1/scores.json")
    effects=[]
    for n in (14,15):
        off,on=[mean(row["values"][f"ghz{n}"]["score"] for row in dd["blocks"] if row["dd"]==flag)
                for flag in (False,True)]
        effects.append([n,off,on,on-off])
    write("dd.csv",[["GHZ size","DD off","DD on","On minus off"]]+effects)
    write("neighbors.csv",[["Site","Block 1","Block 2","Effect","Lower","Upper"]]+
          [[q,*v["blocks"],v["mean"],v["mean"]-v["simultaneous_half_width"],
            v["mean"]+v["simultaneous_half_width"]] for q,v in near["one_minus_zero"].items()])
    write("pilot_tests.csv",[["Experiment","Score","Lower","Threshold","Test"]]+
          [[f"Mermin-{n}",v["normalized"],v["lower"],v["threshold"],"Conditional, simultaneous"]
           for n,v in mer.items()]+[["Cluster-22 random",mu,lower,.5,"Pointwise, one pilot"]])
    print("Validated",len(table)-1,"candidate rows")


if __name__=="__main__":
    main()
