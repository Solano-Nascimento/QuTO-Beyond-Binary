"""Emerald exploratory circuits and offline analysis. No provider access."""
from math import log, sqrt, prod
from pathlib import Path
import numpy as np
from qiskit import QuantumCircuit

from src.cluster import create_linear_cluster
from src.cluster_emerald import profile
from src.cluster_packing import evaluate
from src.cluster_random import random_settings, random_score
from src.cluster_two import measurements, estimate
from src.ghz_witness import estimate_witness, _normalise_counts
from src.graph_state import grid_edges, bipartition, evaluate_graph_state

BASE = [f"QB{x}" for x in (53,49,43,44,50,51,45,37,29,30,22,21,20,12,11,10,18,17,25,24,16,8,9,3)]
SIZES = (6, 8, 10, 12, 14, 15, 16)
SNAPSHOT = Path("calibration_data/calibration-data-2026-12-12T05_15_42.060875Z.json")


def layouts():
    cal, nodes, edges = profile(SNAPSHOT)
    def cost(q):
        a, b, p = nodes[q]
        return (a+b)/2 + 1.5*p
    # Rank embeddings by a historical assignment + PRX + CZ proxy.
    def grid(shape):
        pairs = grid_edges(*shape)
        def walk(path):
            i = len(path)
            if i == prod(shape):
                yield sum(cost(q) for q in path)+sum(edges[path[a],path[b]] for a,b in pairs), path
                return
            parents = [path[a] for a,b in pairs if b == i]
            for q in nodes:
                if q not in path and all((v,q) in edges for v in parents):
                    yield from walk(path+[q])
        return min(walk([]))[1]
    # One fixed rooted tree. Extend the frontier without modifying earlier gates.
    def grow(root):
        path, parents, ready = [root], [], [0]
        for i in range(1,16):
            _, j, q = min((edges[v,q]+cost(q)+.004*ready[j], j, q)
                           for j,v in enumerate(path) for q in nodes if q not in path and (v,q) in edges)
            parents.append(j)
            ready[j] += 1
            ready.append(ready[j])
            path.append(q)
        total = sum(cost(q) for q in path)+sum(edges[path[j],path[i+1]] for i,j in enumerate(parents))
        return total+.004*max(ready), path, parents
    _, tree, parents = min(grow(q) for q in nodes)
    return dict(proxy=cal, tree=tree, parents=parents, grids=[grid((3,3)),grid((2,5))])


def grid_pair(shape):
    rows, cols = shape
    n = rows*cols
    edges = list(grid_edges(*shape))
    prep = QuantumCircuit(n)
    prep.h(range(n))
    for step in (1, cols):
        for parity in (0, 1):
            for a,b in edges:
                if b-a == step and (a%cols if step == 1 else a//cols)%2 == parity:
                    prep.cz(a,b)
    prep.barrier()
    for selected in bipartition(n, edges):
        c = prep.copy()
        c.h(list(selected))
        c.measure_all(add_bits=True)
        yield c


def build(mode, config):
    rows = []
    def add(tag, path, circuits, cz, **info):
        for i,c in enumerate(circuits):
            c.name = f"{tag}_{i}"
            rows.append(dict(label=c.name, tag=tag, path=path, cz=cz, circuit=c, **info))
    if mode in ("random22","confirm22"):
        size,seed = (960,2026121323) if mode=="confirm22" else (1024,2026121322)
        draws = random_settings(create_linear_cluster(22, parallel=True), size, seed, 8)
        return [dict(**s, tag="random", path=BASE[:22], cz=21) for s in draws]
    if mode in ("scale", "grids"):
        for n in ((15,18,20,21,22,23,24) if mode == "scale" else ()):
            add(f"path{n}", BASE[:n], measurements(create_linear_cluster(n, parallel=True)), n-1)
        for shape, path in zip(((3,3),(2,5)),config["grids"]):
            add(f"grid{shape[0]}x{shape[1]}", path, grid_pair(shape), len(grid_edges(*shape)), shape=shape)
    elif mode in ("ghz", "dd"):
        for n in (SIZES if mode == "ghz" else (14,15)):
            c = QuantumCircuit(n)
            c.h(0)
            for i,j in enumerate(config["parents"][:n-1],1):
                c.cx(j,i)
            c.barrier()
            z,x = c.copy(),c.copy()
            x.h(range(n))
            for circ in (z,x):
                circ.measure_all()
            add(f"ghz{n}",config["tree"][:n],[z,x],n-1)
    elif mode!="neighbors":
        raise ValueError(mode)
    if mode == "neighbors":
        path = config["tree"]
        center = path.index("QB26")
        adjacent = [path.index(q) for q in ("QB18","QB25","QB34")]
        rng = np.random.default_rng(2026121326)
        for block in range(2):
            for label in rng.permutation(8).tolist():
                c = QuantumCircuit(len(path))
                c.x(center)
                for bit,q in enumerate(adjacent):
                    if label & (1<<bit):
                        c.x(q)
                c.measure_all()
                add(f"block{block}_{label}",path,[c],0,block=block,pattern=label)
    if mode == "ghz":
        for pattern in ("0","1","01","10","0011","1100"):
            bits = (pattern*16)[:16]
            c = QuantumCircuit(16)
            for i,v in enumerate(bits):
                if v == "1":
                    c.x(i)
            c.measure_all()
            add("ref"+pattern,config["tree"],[c],0,bits=bits)
    return rows


def mitigation(rows, counts):
    ref = [(r["bits"],h) for r,h in zip(rows,counts) if "bits" in r]
    rates = np.array([[sum(v for b,v in h.items() if b[-1-i]!=bits[i])/sum(h.values())
                       for i in range(16)] for bits,h in ref])
    a,b = rates[:2]
    delta = 1-a-b
    if np.min(delta) < .3:
        return dict(valid=False, reason="unstable inverse")
    residual = [float(np.max(abs(obs-np.where(np.array(list(bits))=="0",a,b))))
                for (bits,_),obs in zip(ref[2:],rates[2:])]
    # Plug-in inversion of a tensor-product assignment model, no clipping.
    def expectation(hist, n, kind):
        total = 0.
        for key,freq in hist.items():
            y = np.array(list(map(int,key[::-1])))
            p1 = (y-a[:n])/delta[:n]
            val = np.prod(p1)+np.prod(1-p1) if kind=="z" else (1+np.prod(1-2*p1))/2
            total += freq*val
        return float(total/sum(hist.values()))
    processed = {}
    for i,n in enumerate(SIZES):
        processed[n] = expectation(counts[2*i],n,"z")+expectation(counts[2*i+1],n,"x")-1
    return dict(exploratory_only=True, zero_to_one=a.tolist(),one_to_zero=b.tolist(),
                heldout_max_abs_error=residual,processed=processed)


def analyze(mode, rows, counts, shots):
    if len(rows)!=len(counts):
        raise ValueError("Incomplete batch")
    for r,h in zip(rows,counts):
        if _normalise_counts(h,len(r["path"]))[1]!=shots:
            raise ValueError("Invalid count data")
    if mode in ("random22","confirm22"):
        return random_score(rows,counts)
    if mode == "neighbors":
        path = rows[0]["path"]
        q = path.index("QB26")
        data = np.full((2,8),np.nan)
        for r,h in zip(rows,counts):
            data[r["block"],r["pattern"]] = sum(v for s,v in h.items() if s[-1-q]=="0")/shots
        if not np.isfinite(data).all():
            raise ValueError("Missing neighbor pattern")
        diffs = {}
        for i,name in enumerate(("QB18","QB25","QB34")):
            mask = (np.arange(8) & (1<<i))!=0
            effect = data[:,mask].mean(axis=1)-data[:,~mask].mean(axis=1)
            diffs[name] = dict(blocks=effect.tolist(),mean=float(effect.mean()),
                simultaneous_half_width=sqrt(log(2*3/.05)/(8*shots)))
        return dict(error_by_block=data.tolist(),one_minus_zero=diffs)
    out = {}
    for i in range(0,len(rows),2):
        r = rows[i]
        n,tag = len(r["path"]), r["tag"]
        pair = counts[i:i+2]
        if "bits" in r:
            continue
        if tag.startswith("path"):
            value = evaluate(*pair,n,half_credit=True).score
            extra = dict(original=estimate(*pair,n).score)
        elif "shape" in r:
            value = evaluate_graph_state(*pair,n,list(grid_edges(*r["shape"]))).score
            extra = {}
        else:
            e = estimate_witness(*pair,n)
            value = e.fidelity_lower_bound
            extra = dict(z=e.p_z,x=e.p_x)
        out[tag] = dict(score=value,lower95=value-sqrt(log(20)/shots),**extra)
    for result in out.values():
        result["family_lower95"] = result["score"]-sqrt(log(len(out)/.05)/shots)
    if mode == "ghz":
        out["readout"] = mitigation(rows,counts)
        if "zero_to_one" in out["readout"]:
            a,b = np.array(out["readout"]["zero_to_one"]),np.array(out["readout"]["one_to_zero"])
            def visibility(n):
                z = (np.prod(1-a[:n])+np.prod(1-b[:n])+np.prod(a[:n])+np.prod(b[:n]))/2
                x = (1+np.prod(1-a[:n]-b[:n])+np.prod(b[:n]-a[:n]))/2
                return float(z+x-1)
            training = SIZES[:4]
            ratio = [out[f"ghz{n}"]["score"]/max(visibility(n),1e-8) for n in training]
            if min(ratio)>0 and min(map(visibility,SIZES))>0:
                slope,offset = np.polyfit(np.array(training)-1,np.log(ratio),1)
                out["model"] = {n:dict(readout_only=visibility(n),
                    prediction=float(visibility(n)*np.exp(offset+slope*(n-1))),
                    held_out=n not in training) for n in SIZES}
    return out
