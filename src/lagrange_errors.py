"""LAGRANGE Level 5 controls. No hardware activity at import."""
from dataclasses import asdict
import json
from math import pi
from random import Random

from qiskit import QuantumCircuit
from src.ghz5_tomography import ROOT, LAYOUT, circuits
from src.ghz5_live_preflight import check_default, LOCK, digest, OUTPUT
from src.ghz_witness import estimate_witness

OUT = ROOT/'results/processed/lagrange/error_study'
RAW = ROOT/'results/raw/lagrange_error_study'
SHOTS = 512
SEED = 51338


def check(ok, label):
    if not ok:
        raise ValueError(label)


def plan():
    batch = {}
    source = circuits()
    for axis in 'ZX':
        ref = source[axis*5]
        for arm in ('base','idle','pair'):
            name = arm+'_'+axis
            qc = ref.copy(name=name)
            del qc.data[13:]
            qc.barrier()
            if arm == 'idle':
                for q in range(5):
                    qc.delay(120e-9,q,unit='s')
            if arm == 'pair':
                qc.cz(0,2)
                qc.cz(0,2)
            qc.barrier()
            for inst in ref.data[13:]:
                qc.append(inst)
            batch[name] = qc
    for i in range(32):
        name = f'input_{i:05b}'
        qc = QuantumCircuit(5,5,name=name)
        for j,q in enumerate(LAYOUT):
            if (i>>j)&1:
                qc.r(pi,0,q)
        qc.barrier()
        qc.measure(list(LAYOUT),range(5))
        batch[name] = qc
    return batch


def definition(b, block, batch):
    names = sorted(batch)
    Random(SEED+block).shuffle(names)
    job = b.create_circuit_job_definition([batch[n] for n in names],shots=SHOTS)
    check(str(job.calibration_set_id)==LOCK and job.shots==512 and
          str(job.dd_mode)=='disabled' and str(job.heralding_mode)=='none'
          and [x.name for x in job.circuits]==names, 'job options')
    return job


def timing(job, compiler):
    # Stop after the schedule-level passes, before conversion to a playlist.
    schedules,ctx = compiler.compile(circuits=job.circuits)
    out = {}
    for circuit,sc in zip(job.circuits,schedules,strict=True):
        events = []
        for channel, seq in sorted(sc.items()):
            check(ctx['builder'].channels[channel].sample_rate==2e9,'sample rate')
            start = 0
            for op in seq:
                kind = type(op).__name__
                if kind != 'Wait':
                    events.append([channel,kind,start,op.duration])
                start += op.duration
        out[circuit.name] = events
    return out


def validate(job, events):
    ref = json.loads(OUTPUT.read_text())
    for circuit in job.circuits:
        ins = asdict(circuit)['instructions']
        check(digest(ins[-5:])==ref['measurements_sha256'],'wiring')
        if not circuit.name.startswith('input'):
            check(digest(ins[:13])==ref['prefix_sha256'],'prefix')
            check(sum(x['name']=='cz' for x in ins)==(6 if circuit.name.startswith('pair') else 4),'CZ count')
    for axis in 'ZX':
        base,idle,pair = [events[a+'_'+axis] for a in ('base','idle','pair')]
        end, = [e[2] for e in events['base_Z'] if e[1]=='ReadoutTrigger']
        check(len([e for e in base if e[1]=='FluxPulse'])==4,'base CZ')
        shifted = [[c,k,t+240 if t>=end else t,d] for c,k,t,d in base]
        check(idle == shifted,'idle schedule mismatch')
        extra = [[c,k,t,120] for c,k in [('QB1__drive.awg','IQPulse'),('QB3__drive.awg','IQPulse'),
                 ('TC-1-3__flux.awg','FluxPulse')] for t in (end,end+120)]
        check(sorted(pair)==sorted(idle+extra),'pair schedule mismatch')


def preflight(b):
    from src.ghz_lagrange import lagrange_star_layout
    check_default(b)
    check(tuple(lagrange_star_layout(b))==LAYOUT and
          (b.max_circuits is None or b.max_circuits>=38),'layout or limit')
    cal = b.client.get_calibration_set(b._calibration_set_id)
    check(not cal.invalid and str(cal.observation_set_id)==LOCK,'calibration')
    duration, = [x.value for x in cal.observations if not x.invalid and
                 x.dut_field=='gates.cz.crf_acstarkcrf.QB1__QB3.duration']
    check(abs(duration-60e-9)<1e-15,'CZ duration')
    comp = b.client.get_standard_compiler()
    comp.final_stages = []
    batch = plan()
    blocks = []
    for i in range(1,11):
        job = definition(b,i,batch)
        events = timing(job,comp)
        validate(job,events)
        if i==1:
            reference = events
        check(events==reference,'schedule drift')
        blocks.append(dict(order=[c.name for c in job.circuits],
                           sha256=digest([asdict(c) for c in job.circuits])))
    check_default(b)
    return dict(calibration=LOCK,shots=SHOTS,sample_rate=2000000000,cz_seconds=duration,
                blocks=blocks,pulses=reference)


def read(path):
    return json.loads(path.read_text())


def verify(folder, block, seen, *, settings=38, calibration=LOCK):
    from datetime import datetime
    uid = read(folder/'job.json')['job_id']
    raw = read(folder/'raw.json')
    payload = read(folder/'returned.json')
    check(uid and uid not in seen and raw['job_id']==uid, 'job ID')
    check(payload['calibration']==calibration and payload['shots']==SHOTS and
          digest(payload['circuits'])==block['sha256']==digest(read(folder/'submitted.json')),
          'payload mismatch')
    check([r['name'] for r in raw['records']]==block['order'],'order')
    hists = {}
    for r in raw['records']:
        hist = r['counts']
        check(r['calibration']==calibration and r['shots']==sum(hist.values())==512 and
              all(len(k)==5 and set(k)<=set('01') and type(v)==int and v>=0
                  for k,v in hist.items()),'histogram')
        hists[r['name']] = hist
    check(len(hists)==settings,'settings')
    def stamp(status):
        value, = [e['timestamp'] for e in read(folder/'timeline.json') if e['status']==status]
        return datetime.fromisoformat(value)
    cost = (stamp('execution_ended')-stamp('execution_started')).total_seconds()
    check(cost>0,'execution time')
    seen.add(uid)
    return uid,cost,hists


def execute(b, *, authorized, seconds, active_shots, project_checked, fresh):
    check(authorized and project_checked and fresh and seconds>=100
          and 0<=active_shots<=2500000-38*512, 'authorization or resources')
    frozen = read(OUT/'preflight.json')
    check(preflight(b)==frozen and len(frozen['blocks'])==10,'frozen plan')
    comp = b.client.get_standard_compiler()
    comp.final_stages = []
    batch = plan()
    spent = 0.
    seen = set()
    RAW.mkdir(exist_ok=False)
    for i, block in enumerate(frozen['blocks'],1):
        check(spent+10<=100,'budget')
        check_default(b)
        job = definition(b,i,batch)
        submitted = [asdict(c) for c in job.circuits]
        check(digest(submitted)==block['sha256'] and timing(job,comp)==frozen['pulses'],'drift')
        check_default(b)
        folder = RAW/f'block_{i:02}'
        dispatch(b, job, folder, seen)
        _, cost, _ = verify(folder,block,seen)
        spent += cost
        print('validated',i,spent,flush=True)


def dispatch(b, job, folder, seen, *, guard=check_default):
    """Submit once to an exclusive directory and collect, without retry."""
    from src.final_tomography import save
    from qiskit.providers import JobStatus
    import time
    submitted = [asdict(c) for c in job.circuits]
    folder.mkdir(exist_ok=False)
    save(folder/'submitted.json',submitted)
    tracker = b.client.submit_circuit_job(job)
    uid = str(tracker.job_id)
    save(folder/'job.json',dict(job_id=uid))
    print(folder.name,uid,flush=True)
    check(uid not in seen,'duplicate')
    handle = b.retrieve_job(uid)
    while True:
        guard(b)
        status = handle.status()
        if status==JobStatus.DONE:
            break
        check(status not in (JobStatus.CANCELLED,JobStatus.ERROR),'job failure')
        time.sleep(6)
    result = handle.result()
    records = [dict(name=r['header']['name'],calibration=str(r.get('calibration_set_id')),
                    shots=r['shots'],counts=dict(result.get_counts(k)))
               for k,r in enumerate(result.to_dict()['results'])]
    save(folder/'raw.json',dict(job_id=result.job_id,records=records))
    payload = handle._job_tracker.payload()
    save(folder/'returned.json',dict(shots=payload.shots,calibration=str(payload.calibration_set_id),
         circuits=[asdict(c) for c in payload.circuits]))
    save(folder/'timeline.json',[dict(status=e.status,timestamp=e.timestamp.isoformat())
                                for e in handle._job_tracker.job_data.timeline])
    guard(b)
