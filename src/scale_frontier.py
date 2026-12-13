"""Synthetic GHZ and cluster sensitivity to two distinct noise parameters."""
import csv
from math import log, sqrt
from pathlib import Path
import numpy as np
from src.cluster_emerald import profile
from src.emerald_screen import SNAPSHOT
from src.stim_scalability import run_sweep


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cal,nodes,edges = profile(SNAPSHOT)
    cz = float(np.median(list(edges.values()))*5/4)
    ro = float(np.median([(a+b)/2 for a,b,_ in nodes.values()]))
    print("Historical proxy",cal,cz,ro)
    dest = Path("results/simulated/cluster_diagnostics")
    dest.mkdir(parents=True,exist_ok=True)
    fig,axes = plt.subplots(1,2,figsize=(11,4.7),layout="constrained",sharey=True)
    data = []
    for ax,fam in zip(axes,("linear","ghz")):
        for i,(label,g,r) in enumerate([("Historical proxy",cz,ro),("CZ only",cz,0),
                            ("Readout only",0,ro),("Both / 10",cz/10,ro/10),
                            ("Both / 100",cz/100,ro/100)]):
            rows = run_sweep(fam,[10,20,50,100,200,500,1000],g,r,2048,3,20261213+10000*i)
            for row in rows:
                row.update(scenario=label,lower=row["score"]-sqrt(log(20)/6144))
            data.extend(rows)
            ax.plot([row["n"] for row in rows],[row["lower"] for row in rows],
                    marker="o",ms=4,label=label)
        ax.axhline(.5,ls="--",color="#444444",lw=1)
        ax.set(xscale="log",xlabel="Qubits",title="Linear cluster" if fam=="linear" else "GHZ chain")
        ax.set_xticks([10,20,50,100,200,500,1000],["10","20","50","100","200","500","1000"])
        ax.grid(alpha=.18)
    axes[0].set_ylabel("Two-setting score, pointwise lower 95%")
    fig.suptitle("Stim simulation  |  Independent Pauli and readout errors")
    axes[0].legend(fontsize=8,loc="lower left")
    fig.savefig(dest/"stim_frontier.png",dpi=160)
    with (dest/"stim_frontier.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=data[0])
        writer.writeheader()
        writer.writerows(data)


if __name__=="__main__":
    main()
