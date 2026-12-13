"""Regenerate local review tables and figures without credentials."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from src.hardware.cluster_family import confirmation, validate
from src.hardware.emerald_screen import ROOT, read, audit
from src.cluster_diagnostics import syndromes

OUT = Path("results/processed/cluster_diagnostics")
FAMILY = ROOT/"garnet_confirm_cluster12_20261213-101407"


def export(name, data):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=data[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def family():
    exp = read(FAMILY/"manifest.json")
    validate(exp)
    result = confirmation(exp,FAMILY)
    if result != read(FAMILY/"scores.json"):
        raise ValueError("Check family summary")
    export("garnet_family.csv",result["scores"])
    matrix = np.sum([run["confusion_by_color"] for run in result["runs"]],axis=0)
    labels = [r["target"] for r in result["scores"]]
    return labels, matrix / matrix.sum(axis=2,keepdims=True)


def scale():
    folder = ROOT/"emerald_screen_scale_v1"
    result = audit(folder)
    exp = read(folder/"manifest.json")
    h = read(folder/"job_000/raw.json")["counts"]
    sites, curve = [], []
    for i,r in enumerate(exp["rows"]):
        if not r["tag"].startswith("path"):
            continue
        path = r["path"]
        n = len(path)
        if i%2==0:
            curve.append(dict(n=n,**result[r["tag"]]))
        hist = syndromes(h[i],n,i%2)
        for q in range(i%2,n,2):
            rate = sum(v for failed,v in hist.items() if q in failed)/exp["shots"]
            sites.append(dict(n=n,logical=q,center=path[q],failure=rate))
    export("emerald_scale.csv",curve)
    export("emerald_scale_sites.csv",sites)
    return curve


def ghz():
    folder = ROOT/"emerald_screen_ghz_v1"
    if not (folder/"scores.json").exists():
        return
    result = audit(folder)
    if "model" not in result:
        return
    table = []
    for n,item in result["model"].items():
        row = result[f"ghz{n}"]
        table.append(dict(n=n,**row,**item,processed_exploratory=result["readout"]["processed"][n]))
    export("emerald_ghz.csv",table)
    fig,axes = plt.subplots(1,2,figsize=(11,4.7),layout="constrained")
    x = [r["n"] for r in table]
    for key,label,color in [("score","Measured","#116464"),("prediction","Fitted on 6–12","#c0631b"),
                            ("readout_only","Independent assignment model","#4867a4")]:
        axes[0].plot(x,[r[key] for r in table],"o-",label=label,color=color)
    axes[0].axhline(.5,ls="--",color="#444444")
    axes[0].axvspan(13,16.3,alpha=.07,color="#b35710")
    axes[0].set(xticks=x,xlabel="Qubits",ylabel="Two-setting score",title="GHZ scaling and held-out predictions")
    axes[0].legend(fontsize=8)
    meta = read(folder/"manifest.json")
    q = meta["config"]["tree"].index("QB26")
    h = read(folder/"job_000/raw.json")["counts"]
    chosen = [(r,counts) for r,counts in zip(meta["rows"],h) if "bits" in r and r["bits"][q]=="1"]
    error = [100*sum(v for b,v in counts.items() if b[-1-q]=="0")/sum(counts.values())
             for _,counts in chosen]
    bars = axes[1].bar([r["bits"][:4] for r,_ in chosen],error,color=["#4867a4","#116464","#116464"])
    axes[1].bar_label(bars,fmt="%.2f%%",padding=4)
    axes[1].set(ylim=(0, max(error)*1.25),xlabel="Repeated pattern, logical q0 first",
                ylabel="Reported 0 when preparing 1 (%)",title="QB26 depends on spectator pattern")
    fig.suptitle("Emerald  |  Same tree and calibration, 4,096 shots per circuit")
    fig.savefig(OUT/"emerald_ghz.png",dpi=165)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    labels, matrix = family()
    curve = scale()
    fig,axes = plt.subplots(1,3,figsize=(14,4.7),width_ratios=[1.45,1,1],layout="constrained")
    ax = axes[0]
    x = [r["n"] for r in curve]
    for key,label,color in [("score","Half credit","#086763"),("original","Original","#4977b1"),
                            ("family_lower95","Simultaneous lower","#b65e16")]:
        ax.plot(x,[r[key] for r in curve],"o-",label=label,color=color,ms=5)
    ax.axhline(.5,ls="--",color="#505860",lw=1)
    ax.set(xticks=x,xlabel="Qubits",ylabel="Score",title="Emerald  |  One matched pilot")
    ax.grid(alpha=.14)
    ax.legend(fontsize=9)
    for i,m in enumerate(matrix):
        ax = axes[i+1]
        ax.imshow(m,cmap="Blues",vmin=0,vmax=1)
        ax.set(xticks=range(8),yticks=range(8),xticklabels=labels,yticklabels=labels,
               xlabel="Decoded label",ylabel="Prepared label",
               title=f"Garnet  |  {'Even' if i==0 else 'Odd'} X   {np.trace(m)/8:.1%}")
        ax.tick_params(labelsize=8)
        for a,b in np.ndindex(m.shape):
            if m[a,b]>=.005:
                ax.text(b,a,f"{100*m[a,b]:.0f}",ha="center",va="center",fontsize=8,
                        color="white" if a==b else "#264866")
    fig.suptitle("Linear cluster scaling and eight graph-basis targets on 12 qubits",fontsize=15)
    fig.supxlabel("Emerald limits cover nine designs. Garnet confusion matrices show percentages across ten fresh jobs.",fontsize=10)
    fig.savefig(OUT/"scale_and_family.png",dpi=165)
    ghz()


if __name__=="__main__":
    main()
