"""Editable standalone evidence charts for the final presentation."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from src.final_cluster_audit import RAW, read, confirmations, random_pilot

OUT=Path("submission/final_review")
plt.rcParams.update({"svg.fonttype":"none","font.size":12,"axes.spines.right":False,
                     "axes.spines.top":False,"axes.spines.left":False,"axes.spines.bottom":False,
                     "axes.titleweight":"bold","text.color":"#102c42","axes.labelcolor":"#102c42",
                     "xtick.color":"#264357","ytick.color":"#264357"})
blue="#2e5891"
teal="#00766e"
amber="#ad4e18"


def export(fig,name):
    for suffix in ("svg","png"):
        fig.savefig(OUT/(name+"."+suffix),dpi=185,bbox_inches="tight",pad_inches=.18)
    plt.close(fig)


def main():
    stats,seen=confirmations()
    random_pilot(seen)
    lower=random_pilot(seen,confirmation=True)["lower"]
    fig,ax=plt.subplots(figsize=(9,4.7))
    labels=["21 sites   Half credit","22 sites   Half credit","22 sites   Random masks"]
    vals=[.5129567135857626,.4967823971795125,lower]
    for i,(l,v) in enumerate(zip(labels,vals)):
        y=2-i
        col=amber if i==2 else teal if i==0 else blue
        ax.plot([.5,v],[y,y],color=col,lw=5)
        ax.scatter(v,y,s=105,color=col,zorder=3)
        ax.text(v+(.002 if v>.5 else -.002),y,f"{v:.4f}",color=col,va="center",
                ha="left" if v>.5 else "right",weight="bold",bbox=dict(fc="white",ec="none",pad=1))
    ax.axvline(.5,ls="--",color="#536675",zorder=0)
    ax.set(yticks=[2,1,0],yticklabels=labels,xlim=(.476,.561),ylim=(-.6,2.65),
           xlabel="One-sided 95% lower limit")
    ax.set_title("Emerald   |   22 sites confirmed with random stabilizers",loc="left",pad=16)
    fig.text(.125,-.075,"Each result uses ten fresh jobs. Random sampling used 960 stabilizers with eight shots each.\nThe scores test different observables against the same threshold.",fontsize=10)
    export(fig,"01_scale")
    fig,ax=plt.subplots(figsize=(9,5.1))
    for j,r in enumerate(stats):
        col=teal if j<8 else blue
        ax.plot([.5,r["lower"]],[9-j]*2,lw=3,color=col)
        ax.scatter(r["lower"],9-j,color=col,s=42)
        ax.text(r["lower"]+.004,9-j,f"{r['lower']:.4f}",va="center",fontsize=10)
    ax.axvline(.5,ls="--",color="#536675")
    ax.set(yticks=list(range(10))[::-1],yticklabels=[r["target"] for r in stats],xlim=(.49,.72),
           xlabel="Simultaneous lower limit within each family")
    ax.set_title("Eight Garnet targets and two Emerald grids cleared 0.5",loc="left",pad=18)
    fig.text(.125,-.075,"Ten fresh jobs per family. Bonferroni correction across eight labels or two grids.\nOnly the ideal 12-site targets are known to be mutually orthogonal.",fontsize=10)
    export(fig,"02_flexibility")
    d=read(RAW/"emerald_screen_neighbors_v1/scores.json")
    byblock=np.array(d["error_by_block"]).reshape(2,4,2).mean(axis=2)*100
    fig,ax=plt.subplots(figsize=(8.6,4.6))
    bars=ax.bar(["0   0","1   0","0   1","1   1"],byblock.mean(axis=0),color=[blue,blue,blue,amber],width=.58)
    ax.bar_label(bars,fmt="%.2f%%",padding=5,fontweight="bold")
    ax.set(ylim=(0,13),xlabel="Prepared states of QB25 and QB34",ylabel="QB26 error rate (%)")
    ax.set_title("QB26 returned more errors with both neighbors in state 1",loc="left",pad=14)
    fig.text(.125,-.09,"QB26 was prepared in state 1. Each bar pools 4,096 shots over both QB18 settings and two blocks.\nThis contrast includes preparation and readout effects.",fontsize=10)
    export(fig,"03_neighbors")


if __name__=="__main__":
    main()
