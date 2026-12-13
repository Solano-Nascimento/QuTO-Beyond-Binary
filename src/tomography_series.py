"""Fresh confirmations only. No CLI submission or automatic resumption."""
from datetime import datetime
import json
from math import sqrt
from statistics import mean, stdev

from src import final_tomography as t
from src.ghz5_live_preflight import PENALTY

RAW = t.ARCHIVE.parent/'ghz5_tomography_confirmation'
OUT = t.REPORT.parent/'ghz5_tomography_confirmation'
PILOT = '01a26cef-eba6-713c-8082-cf9ce6353cbe'
N = 10


def read(path):
    return json.loads(path.read_text())


def elapsed(path):
    events = read(path/'timeline.json')
    def stamp(status):
        value, = [e['timestamp'] for e in events if e['status'] == status]
        return datetime.fromisoformat(value)
    seconds = (stamp('execution_ended')-stamp('execution_started')).total_seconds()
    t.require(seconds > 0, 'duration')
    return seconds


def verify(path, seen):
    uid = read(path/'job.json')['job_id']
    t.require(uid and uid not in seen and uid != PILOT, 'duplicate job')
    counts = t.validated_counts(path)
    manifest = read(t.OUTPUT)
    submitted = read(path/'intent.json')['circuits']
    t.require(len(counts) == 243 and [t.digest(c) for c in submitted] ==
              [e['sha256'] for e in manifest['batch']], 'submitted circuit drift')
    seen.add(uid)
    return dict(job_id=uid, seconds=elapsed(path), **t.compare(counts,t.LOCK)), counts


def execute(backend, *, seconds, active_shots, project_verified, no_duplicate, authorized):
    t.require(project_verified and no_duplicate and authorized, 'approval')
    t.require(seconds >= 600 and 0 <= active_shots <= 2500000-124416, 'resources')
    t.require(read(t.ARCHIVE/'job.json')['job_id'] == PILOT, 'pilot')
    t.validated_counts(t.ARCHIVE)
    RAW.mkdir(exist_ok=False)
    seen = set()
    spent = 0.
    for index in range(1,N+1):
        path = RAW/f'run_{index:02}'
        t.require(spent + 60 <= 600, 'remaining budget')
        uid = t.submit_once(backend, archive=path, seconds=seconds-spent,
                            active_shots=active_shots, project_verified=project_verified,
                            no_duplicate=no_duplicate, authorized=authorized)
        print(index, uid, flush=True)
        t.require(uid not in seen and uid != PILOT, 'duplicate ID')
        t.collect(backend, archive=path)
        row, _ = verify(path, seen)
        spent += row['seconds']
        print('validated', index, 'cumulative seconds', spent, flush=True)


def summarize(rows):
    t.require(len(rows) == N and len({r['job_id'] for r in rows}) == N and
              all(r['job_id'] != PILOT for r in rows), 'incomplete or duplicate series')
    f = [r['linear_F'] for r in rows]
    sd = stdev(f)
    gaps = [r['difference'] for r in rows]
    return dict(runs=N, shots=124416*N, seconds=sum(r['seconds'] for r in rows),
                mean=mean(f), sample_sd=sd, margin=(mean(f)-.5)/sd if sd else None,
                pooled_lower95=mean(f)-PENALTY/sqrt(N), penalty=PENALTY/sqrt(N),
                certified_runs=sum(r['lower95'] > .5 for r in rows),
                projected_mean=mean(r['projected_F'] for r in rows),
                witness_mean=mean(r['witness'] for r in rows),
                paired_mean=mean(gaps), paired_sd=stdev(gaps),
                paired_se=stdev(gaps)/sqrt(N),
                paired_positive=sum(x > 0 for x in gaps),
                paired_t95=[mean(gaps)+sign*2.2621571628540993*stdev(gaps)/sqrt(N)
                            for sign in (-1,1)])


def audit():
    from collections import Counter
    from src.ghz5_tomography import analyze
    seen, rows, pooled = set(), [], {}
    folders = sorted(RAW.glob('run_*'))
    t.require([p.name for p in folders] == [f'run_{i:02}' for i in range(1,N+1)], 'run set')
    for i, folder in enumerate(folders,1):
        row, counts = verify(folder,seen)
        rows.append(dict(run=i,**row))
        for setting,hist in counts.items():
            pooled.setdefault(setting,Counter()).update(hist)
    stats = summarize(rows)
    check = analyze(pooled, t.SHOTS*N)
    t.require(abs(check['linear_F']-stats['mean']) < 1e-12 and
              abs(check['witness']-stats['witness_mean']) < 1e-12, 'pooled check')
    times = [[datetime.fromisoformat(e['timestamp']) for e in read(path/'timeline.json')]
             for path in folders]
    t.require(all(max(a) < min(b) for a,b in zip(times,times[1:])), 'overlapping jobs')
    return rows, stats, pooled


def export():
    import csv
    import matplotlib.pyplot as plt
    import numpy as np
    from src.ghz5_tomography import reconstruct
    rows, stats, pooled = audit()
    OUT.mkdir(exist_ok=False)
    t.save(OUT/'summary.json',stats)
    with (OUT/'runs.csv').open('x') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    fig,axes = plt.subplots(2,2,figsize=(9,8),layout='constrained')
    for ax, name, matrix in zip(axes,('Linear','Projected'),reconstruct(pooled,N*t.SHOTS)):
        np.save(OUT/(name+'.npy'),matrix)
        for panel,label,values in zip(ax,('real','imaginary'),(matrix.real,matrix.imag)):
            img = panel.imshow(values,cmap='RdBu_r',vmin=-.55,vmax=.55)
            panel.set(title=f'{name} · {label}',xlabel='Column',ylabel='Row')
    fig.colorbar(img,ax=axes)
    fig.suptitle('GHZ-5 · pooled density matrix · 10 fresh jobs')
    fig.savefig(OUT/'density.png',dpi=150)
    plt.close(fig)
    fig,(ax,bx) = plt.subplots(1,2,figsize=(10,4),layout='constrained')
    x = range(1,11)
    for key,label,color in [('linear_F','Linear fidelity','#006d77'),
                            ('witness','Matched witness','#cb4b16')]:
        values = [r[key] for r in rows]
        ax.plot(x,values,'o-',color=color,label=label)
    ax.scatter(x,[r['lower95'] for r in rows],marker='v',color='#54547a',label='Linear 95% lower')
    ax.axhline(.5,ls=':',color='black')
    ax.set(xlabel='Fresh job',ylabel='Estimate',xticks=list(x))
    ax.legend(fontsize=8)
    bx.boxplot([[r[k] for r in rows] for k in ('linear_F','witness')],widths=.4)
    for r in rows:
        bx.plot([1,2],[r['linear_F'],r['witness']],'.-',alpha=.55,color='#006d77')
    bx.set(xticks=[1,2],xticklabels=['Linear','Matched witness'],title='Paired distributions')
    fig.savefig(OUT/'fidelity.png',dpi=150)
    plt.close(fig)
