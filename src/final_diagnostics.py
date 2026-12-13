"""Offline-only Emerald generator diagnostics and Garnet target checks."""
from collections import Counter
import csv
from math import sqrt
import re

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from src.cluster_confirm import ROOT, DEST, protocol, audit, read
from src.cluster_two import estimate
from src.ghz_witness import estimate_witness


def generators():
    ref = protocol()
    assert len(audit(DEST, ref)) == 10
    pairs = [read(run/'raw.json')['counts'] for run in sorted(DEST.glob('run_*'))]
    folder = ROOT/'results/raw/cluster_batches/b72687f4d6314e6a9b20cf295b62989a'
    raw = read(folder/'raw.json')['counts']
    cases = [(ref,pairs)]
    for i, exp in enumerate(read(folder/'plan.json')['experiments']):
        pair = raw[2*i:2*i+2]
        n = len(exp['layout'])
        assert estimate(*pair,n).score == read(folder/'estimate.json')[str(n)]['score']
        cases.append((exp,[pair]))
    for plan, runs in cases:
        layout = plan['layout']
        n = len(layout)
        for i, qb in enumerate(layout):
            counts = sum((Counter(pair[i%2]) for pair in runs), Counter())
            total = sum(counts.values())
            assert total == 4096*len(runs)
            failures = sum(v for key,v in counts.items()
                           if sum(map(int,key[::-1][max(0,i-1):i+2])) % 2)
            p = failures/total
            z = 1.959964
            width = z*sqrt(p*(1-p)/total + z*z/(4*total**2))
            center = p+z*z/(2*total)
            yield (n,i,qb,total,failures,p,(center-width)/(1+z*z/total),
                   (center+width)/(1+z*z/total))


LAYOUT = (9,4,8,10,14)


def garnet(flip, minus):
    """Native PRX/CZ on physical wires. Return preparation, Z and X circuits."""
    prep = QuantumCircuit(20,5)
    root = LAYOUT[0]-1
    prep.r(np.pi/2, np.pi/2, root)
    for leaf in LAYOUT[1:]:
        prep.r(np.pi/2,-np.pi/2,leaf-1)
        prep.cz(root,leaf-1)
        prep.r(np.pi/2,np.pi/2,leaf-1)
    if minus:
        prep.r(np.pi,0,root)
        prep.r(np.pi,np.pi/2,root)
    if flip:
        prep.r(np.pi,0,root)
    settings = []
    for axis in 'ZX':
        qc = prep.copy()
        qc.barrier()
        for i,q in enumerate(LAYOUT):
            if axis == 'X':
                qc.r(np.pi/2,-np.pi/2,q-1)
            qc.measure(q-1,i)
        settings.append(qc)
    return prep, *settings


def adapted(z,x,flip,minus):
    def relabel(hist,flag):
        return {format(int(k,2)^int(flag),'05b'):v for k,v in hist.items()}
    return estimate_witness(relabel(z,flip),relabel(x,minus),5)


def verify_targets():
    cal = read(next((ROOT/'results/raw/ghz').glob('ghz13_garnet_modular_pilot_*/calibration.json')))
    edges = {frozenset(map(int,re.findall(r'QB(\d+)',m['metric'])))
             for m in cal['selected_quality_metrics'] if '.irb.cz.' in m['metric']}
    assert all({9,q} in edges for q in LAYOUT[1:])
    states = []
    for flip in (False,True):
        for minus in (False,True):
            prep,z,x = garnet(flip,minus)
            # Compact the five active wires for exact simulation.
            def compact(qc):
                small = QuantumCircuit(5)
                for inst in qc.data:
                    if inst.operation.name not in ('barrier','measure'):
                        small.append(inst.operation,[LAYOUT.index(qc.find_bit(q).index+1)
                                                     for q in inst.qubits])
                return Statevector.from_instruction(small)
            state = compact(prep)
            states.append(state.data)
            target = np.zeros(32)
            target[int(flip)], target[31-int(flip)] = 1, (-1)**minus
            assert state.equiv(target/sqrt(2))
            hist = [{k:round(1024*v) for k,v in compact(qc).probabilities_dict().items()
                     if v>1e-10} for qc in (z,x)]
            assert adapted(*hist,flip,minus).fidelity_lower_bound == 1
            print(flip, minus, z.depth(), x.depth())
    assert np.allclose(np.array(states).conj() @ np.array(states).T,np.eye(4))


if __name__ == '__main__':
    verify_targets()
    rows = list(generators())
    with (ROOT/'submission/emerald_generators.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('n generator physical shots failures rate wilson_low wilson_high'.split())
        writer.writerows(rows)
    for n in (20,22,24):
        print([(r[1],r[2],round(r[5],4)) for r in sorted(rows,key=lambda r:-r[5]) if r[0]==n][:3])
