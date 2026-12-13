"""Five-party Mermin score. No submission on import or command line."""
from dataclasses import asdict
from itertools import product
from math import sqrt, log
from random import Random
from statistics import mean, stdev

from src import tomography_series as tomo
from src.ghz5_tomography import ROOT, LAYOUT, circuits
from src.ghz5_live_preflight import check_default, LOCK, digest, OUTPUT
from src.ghz_lagrange import lagrange_star_layout
from src.lagrange_errors import read, check, verify, dispatch

RAW = ROOT/'results/raw/ghz/ghz5_mermin'
OUT = ROOT/'results/processed/ghz/ghz5_mermin'
SIGNS = {''.join(s):(-1)**(s.count('Y')//2) for s in product('XY',repeat=5)
         if s.count('Y')%2==0}
BOUND = 8*sqrt(2)
SEED = 516512
SHOTS = 512


def penalty(r):
    return 16*sqrt(2*log(20)/(16*SHOTS*r))


def score(counts):
    check(set(counts)==set(SIGNS),'setting mismatch')
    terms = {}
    for s,h in counts.items():
        check(sum(h.values())==SHOTS and all(len(k)==5 and set(k)<=set('01') and
              type(v)==int and v>=0 for k,v in h.items()),'invalid counts')
        terms[s] = SIGNS[s]*sum((-1)**k.count('1')*v for k,v in h.items())/SHOTS
    return sum(terms.values()),terms


def summarize(rows):
    check(len(rows)==len({r['job_id'] for r in rows})==10,'ten unique jobs required')
    scores = [r['score'] for r in rows]
    mu, sd = mean(scores),stdev(scores)
    return dict(mean=mu,sample_sd=sd,threshold=BOUND,margin=(mu-BOUND)/sd if sd else None,
                pooled_lower95=mu-penalty(10),individual_passes=sum(x-penalty(1)>BOUND for x in scores),
                shots_used=81920,above_bound=mu-penalty(10)>BOUND)


def audit(retrospective):
    seen, rows, tables = set(), [], []
    if retrospective:
        original,summary,_ = tomo.audit()
        check(all(abs(v-summary[k])<1e-12 if isinstance(v,(int,float)) else v==summary[k]
                  for k,v in read(tomo.OUT/'summary.json').items()),'historical statistics')
    else:
        blocks = read(OUT/'protocol.json')['blocks']
        seen = {read(p)['job_id'] for p in tomo.RAW.glob('run_*/job.json')} | {tomo.PILOT}
    for i in range(1,11):
        if retrospective:
            uid = original[i-1]['job_id']
            all_counts = tomo.t.validated_counts(tomo.RAW/f'run_{i:02}')
            counts = {s:all_counts[s] for s in SIGNS}
            cost = None
        else:
            uid,cost,h = verify(RAW/f'run_{i:02}',blocks[i-1],seen,settings=16)
            counts = {s:h['T_'+s] for s in SIGNS}
        value,terms = score(counts)
        rows.append(dict(run=i,job_id=uid,score=value,lower95=value-penalty(1),
                         above_bound=value-penalty(1)>BOUND,seconds=cost,**terms))
        tables.append(counts)
    return rows,summarize(rows),tables


def ideal_checks():
    from qiskit.quantum_info import Statevector
    import numpy as np
    batch=circuits()
    for s,sign in SIGNS.items():
        qc=batch[s]
        check([qc.find_bit(inst.qubits[0]).index for inst in qc.data[-5:]]==list(LAYOUT)
              and [qc.find_bit(inst.clbits[0]).index for inst in qc.data[-5:]]==list(range(5)), 'wiring')
        p=Statevector.from_instruction(qc.remove_final_measurements(inplace=False)).probabilities(qargs=list(LAYOUT))
        expected=[(1+sign*(-1)**k.bit_count())/32 for k in range(32)]
        np.testing.assert_allclose(p,expected,atol=1e-12)
    values = {round(np.prod([complex(*a[i:i+2]) for i in range(0,10,2)]).real)
              for a in product((-1,1), repeat=10)}
    check(values=={-4,4},'local vertices')
    return batch


def definition(b,batch,i):
    order=sorted(SIGNS)
    Random(SEED+i).shuffle(order)
    job=b.create_circuit_job_definition([batch[s] for s in order],shots=SHOTS)
    check(str(job.calibration_set_id)==LOCK and job.shots==512 and not job.qubit_mapping
          and str(job.dd_mode)=='disabled' and str(job.heralding_mode)=='none','options')
    ref=read(OUTPUT)
    hashes={e['setting']:e['sha256'] for e in ref['batch']}
    native=[asdict(c) for c in job.circuits]
    for s,c in zip(order,native,strict=True):
        ops=c['instructions']
        check(c['name']=='T_'+s and digest(c)==hashes[s] and digest(ops[:13])==ref['prefix_sha256']
              and digest(ops[-5:])==ref['measurements_sha256'],'native drift')
    return job,dict(order=['T_'+s for s in order],sha256=digest(native))


def preflight(b):
    check_default(b)
    check(tuple(lagrange_star_layout(b))==LAYOUT and (b.max_circuits is None or b.max_circuits>=16),'layout/limit')
    batch=ideal_checks()
    blocks=[definition(b,batch,i)[1] for i in range(1,11)]
    check_default(b)
    return dict(blocks=blocks,signs=SIGNS,calibration=LOCK,seed=SEED,logical_to_physical=[i+1 for i in LAYOUT],
                setting_order='q0 first',outcome_order='c4 first',shots_per_setting=512,
                maximum_seconds_estimated=60,alpha=.05,threshold=BOUND,individual_penalty=penalty(1),
                pooled_penalty=penalty(10),acceptance='Ten fresh valid jobs. Mean minus pooled penalty strictly above 8 sqrt(2), conditional on local quantum measurements and independent shots.',
                diagnostics='All observable proper-subset correlators with identical local inputs across remote contexts. Paired t tests across jobs, Holm 5% within each dataset. Flag local-model concerns separately.',
                exclusions='No postselection, mitigation, retrospective pooling, outcome-based stopping, retries or replacements.')


def execute(b, *, authorized, seconds, active_shots, project_checked, fresh):
    check(authorized and project_checked and fresh and seconds>=60 and
          0<=active_shots<=2500000-8192,'resources or authorization')
    frozen=read(OUT/'protocol.json')
    check(preflight(b)==frozen and len(frozen['blocks'])==10,'frozen protocol')
    seen={read(p)['job_id'] for p in tomo.RAW.glob('run_*/job.json')} | {tomo.PILOT}
    batch=ideal_checks()
    spent=0.
    RAW.mkdir(exist_ok=False)
    for i,block in enumerate(frozen['blocks'],1):
        check(spent+6<=60,'budget')
        check_default(b)
        job,actual=definition(b,batch,i)
        check(actual==block,'circuit fingerprint or order')
        check_default(b)
        folder=RAW/f'run_{i:02}'
        dispatch(b,job,folder,seen)
        _,seconds_used,h=verify(folder,block,seen,settings=16)
        score({s:h['T_'+s] for s in SIGNS})
        spent+=seconds_used
        print('validated',i,spent,flush=True)
