"""Matched separable probes and candidate analyser schedules for LAGRANGE."""
from dataclasses import asdict
from itertools import product
from math import pi
from random import Random

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from src.lagrange_errors import (LOCK, SHOTS, ROOT, LAYOUT, check, check_default, digest,
                                 timing, dispatch, read, circuits)
from src.final_tomography import save
from src.ghz_lagrange import lagrange_star_layout

OUT = ROOT/'results/processed/lagrange/qb5'
RAW = ROOT/'results/raw/qb5'
SEED = 52061


def references():
    batch = {}
    for root,leaf in product(range(2),repeat=2):
        for slot,axis,sign in [*product('OPS','XY','pm'),('N','Z','p')]:
            name = f'R{root}{leaf}_{slot}{axis}{sign}'
            q = QuantumCircuit(5,5,name=name)
            for bit,wire in [(root,2),(leaf,3)]:
                if bit:
                    q.r(pi,0,wire)
                else:
                    q.delay(32e-9,wire,unit='s')
            q.barrier()
            q.r(pi/2,-pi/2,4)
            q.barrier()
            q.cz(2,4)
            q.r(pi/2,pi/2,4)
            q.r(pi/2,-pi/2,4)
            if axis!='Z':
                q.delay({'O':16e-9,'P':76e-9,'S':92e-9}[slot],3,unit='s')
                q.r(pi/2,(-pi/2 if axis=='X' else 0)+(pi if sign=='m' else 0),3)
            q.barrier()
            if slot!='S':
                q.delay(16e-9,4,unit='s')
            q.barrier()
            q.measure(list(LAYOUT),range(5))
            batch[name]=q
    return batch


def block(b,batch,i,seed=SEED):
    names=sorted(batch)
    Random(seed+i).shuffle(names)
    job=b.create_circuit_job_definition([batch[k] for k in names],shots=SHOTS)
    check(job.shots==512 and str(job.calibration_set_id)==LOCK and not job.qubit_mapping
          and str(job.dd_mode)=='disabled' and str(job.heralding_mode)=='none','options')
    native=[asdict(c) for c in job.circuits]
    check([c['name'] for c in native]==names,'order')
    return job,dict(order=names,sha256=digest(native))


def reference_checks(batch):
    check(len(batch)==52,'incomplete')
    for name,qc in batch.items():
        state = Statevector.from_instruction(qc.remove_final_measurements(inplace=False))
        p = state.probabilities(qargs=list(LAYOUT))
        root,leaf=int(name[1]),int(name[2])
        ideal=np.zeros(32)
        for q4 in ([leaf] if name[5]=='Z' else [0,1]):
            for q5 in [0,1]:
                ideal[root+8*q4+16*q5]=1
        np.testing.assert_allclose(p,ideal/ideal.sum(),atol=1e-12)


def check_schedules(ev):
    for name,events in ev.items():
        def times(prefix):
            return [(t,d) for ch,k,t,d in events if ch.startswith(prefix)]
        check(times('PL-1')==[(720312,2080)] and times('TC-3-5')==[(720096,120)],'trigger')
        check(times('QB5')==[(720064,32),(720096,120),(720216,32),(720248,32)],'QB5 timing')
        q4=[t for t,d in times('QB4') if t>=720064]
        check(q4==dict(O=[720128],P=[720248],S=[720280],N=[])[name[4]],'QB4 timing')


def freeze(b,stage,batch,seed,rule,validator):
    check_default(b)
    check(tuple(lagrange_star_layout(b))==LAYOUT and
          (b.max_circuits is None or b.max_circuits>=len(batch)), 'layout or limit')
    comp=b.client.get_standard_compiler()
    comp.final_stages=[]
    batches=[]
    for i in range(1,11):
        j,entry=block(b,batch,i,seed)
        ev=timing(j,comp)
        validator(ev)
        if i==1:
            schedules=ev
        check(ev==schedules,'schedule drift')
        for c in j.circuits:
            check([(op.locus[0],op.args['key']) for op in c.instructions if op.name=='measure']
                  ==[(f'QB{q+1}',f'c_5_0_{k}') for k,q in enumerate(LAYOUT)],'wiring')
        batches.append(entry)
    check_default(b)
    return dict(stage=stage,calibration=LOCK,seed=seed,shots=SHOTS,rule=rule,blocks=batches,
                schedules=schedules,sample_rate=2000000000)


def reference_plan(b):
    batch=references()
    reference_checks(batch)
    rule=('Primary: per block average QB5 X over both QB4 inputs, contrast QB4 X minus Y '
          'with positive pulses, fixing root 0 and O timing. Mechanism: same contrast p minus m. '
          'Two paired 97.5% t intervals, 9 df. Other cells exploratory. '
          'If phase dependence supported, test balanced opposite-phase analyser with bit relabeling on fresh GHZ.')
    return freeze(b,'references',batch,SEED,rule,check_schedules)


def execute(b,stage,*,authorized,project_ok,fresh,available,queued):
    from src.lagrange_errors import verify
    check(stage in ('references','paired'),'unknown campaign')
    cap=130 if stage=='references' else 300
    check(authorized and project_ok and fresh and available>=cap,'approval/resources')
    frozen=read(OUT/(stage+'.json'))
    batch=references() if stage=='references' else paired()
    check(0<=queued<=2500000-512*len(batch),'queue')
    check((reference_plan(b) if stage=='references' else paired_plan(b))==frozen,'drift')
    comp=b.client.get_standard_compiler()
    comp.final_stages=[]
    path=RAW/stage
    path.mkdir(parents=True,exist_ok=False)
    seen=set()
    spent=0.
    for i,entry in enumerate(frozen['blocks'],1):
        check_default(b)
        check(spent+cap/10<=cap,'budget')
        job,actual=block(b,batch,i,frozen['seed'])
        check(actual==entry and timing(job,comp)==frozen['schedules'],'block drift')
        check_default(b)
        folder=path/f'run_{i:02}'
        dispatch(b,job,folder,seen)
        _,cost,_=verify(folder,entry,seen,settings=len(batch))
        spent+=cost
        print('verified',i,spent,flush=True)
