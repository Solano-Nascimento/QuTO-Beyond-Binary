"""Offline localization, assignment sensitivity and control contrasts."""
from itertools import product,combinations

import numpy as np
import pandas as pd
from scipy.stats import t
from src import ghz5_mermin as mer, lagrange_errors as err, cluster5_audit as cluster
from src.lagrange_error_analysis import block_values
from src.qb5_controls import OUT, RAW, LAYOUT, read, check

BITS=((np.arange(32)[:,None]>>np.arange(5))&1)


def distribution(hist):
    return np.array([hist.get(format(i,'05b'),0) for i in range(32)])/sum(hist.values())


def q5(hist):
    return sum((-1)**int(k[0])*v for k,v in hist.items())/sum(hist.values())


def interval(values,level=.95):
    v=np.asarray(values)
    radius=t.ppf((1+level)/2,len(v)-1)*v.std(ddof=1)/np.sqrt(len(v))
    return dict(mean=v.mean(),low=v.mean()-radius,high=v.mean()+radius)


def spectator():
    data=[mer.tomo.t.validated_counts(mer.tomo.RAW/f'run_{i:02}') for i in range(1,11)]
    sets={'tomography':data,'evenXY':mer.audit(False)[2]}
    rows=[]
    for label,tables in sets.items():
        for axis,j in product('XY',range(4)):
            def contrast(h):
                def avg(k):
                    return np.mean([q5(v) for s,v in h.items() if s[4]==axis and s[j]==k])
                return avg('X')-avg('Y')
            rows.append(dict(source=label,QB5=axis,spectator=f'QB{LAYOUT[j]+1}',
                             **interval([contrast(h) for h in tables])))
    return pd.DataFrame(rows)


def matrices():
    seen=set()
    out=[]
    for i,b in enumerate(read(err.OUT/'preflight.json')['blocks'],1):
        _,_,h=err.verify(err.RAW/f'block_{i:02}',b,seen)
        out.append(block_values(h)[1])
    return np.array(out)


def independent(a):
    model=np.ones((32,32))
    for j in range(5):
        for v in range(2):
            ix=BITS[:,j]==v
            p=a[ix][:,~ix].sum()/16
            model[ix]*=np.where(ix,1-p,p)
    return model


def correlations(a):
    rows=[]
    for i,j in combinations(range(5),2):
        x=(BITS[:,None,i]!=BITS[None,:,i])
        y=(BITS[:,None,j]!=BITS[None,:,j])
        joint=(a*x*y).sum(axis=1)
        pred=(a*x).sum(axis=1)*(a*y).sum(axis=1)
        rows.append(dict(pair=f'QB{LAYOUT[i]+1}-QB{LAYOUT[j]+1}',joint=joint.mean(),
                         independent=pred.mean(),excess=(joint-pred).mean()))
    return pd.DataFrame(rows).sort_values('excess',ascending=False)


def folds(mats):
    rows=[]
    for i,a in enumerate(mats):
        train=np.delete(mats,i,axis=0).mean(axis=0)
        for label,model in [('raw',np.eye(32)),('product',independent(train)),('full',train)]:
            corrected=a@np.linalg.inv(model)
            rows.append(dict(block=i+1,model=label,condition=np.linalg.cond(model),
                prediction_tv=np.abs(model-a).sum()/64,
                inverse_tv=np.abs(corrected-np.eye(32)).sum()/64,
                negative_mass=np.maximum(-corrected,0).sum()/32))
    return pd.DataFrame(rows)


def witness_data(family):
    """Return frequencies and pass indicators in assignment-matrix wire order."""
    from src.submission_tables import GHZ,zx
    if family=='GHZ-5':
        files=read(GHZ/'ghz5_lagrange_10runs_20261212T143834Z_ad2d80a0_run_manifest.json')['runs']
        freq=np.array([[distribution(read(err.ROOT/r['raw_json'])['settings'][k]['raw_counts'])
                        for k in 'ZX'] for r in files])
        passed=np.array([np.isin(range(32),[0,31]),BITS.sum(axis=1)%2==0])
        expected=zx(5)[0]
    else:
        expected=[r[-2] for r in cluster.audit()[0]]
        files=[f for name in cluster.BATCHES for f in sorted((cluster.ROOT/'raw'/name).glob('job_*.json'))]
        # At index i in calibration order, find outcome integer in cluster order.
        logical=BITS[:,[LAYOUT.index(q) for q in (0,1,3,2,4)]]
        index=logical@(1<<np.arange(5))
        freq=np.array([[distribution(r['counts'])[index] for r in read(f)['results']] for f in files])
        passed=np.array([np.all([logical[:,max(0,j-1):j+2].sum(axis=1)%2==0
                                 for j in range(k,5,2)],axis=0) for k in (0,1)])
    np.testing.assert_allclose((freq*passed).sum(axis=(1,2))-1,expected)
    return freq,passed


def mitigation(mats,reps=2000):
    """Resample independent calibration blocks and complete witness job pairs."""
    rng=np.random.default_rng(55042)
    rows=[]
    for family in ['GHZ-5','Cluster-5']:
        data,passes=witness_data(family)
        for label,model in [('raw',lambda a:np.eye(32)),('product',independent),('full',lambda a:a)]:
            def inv(x):
                return np.linalg.inv(model(x))
            q=data@inv(mats.mean(0))
            scores=(q*passes).sum(axis=(1,2))-1
            sampled=[]
            for _ in range(reps):
                a=mats[rng.integers(10,size=10)].mean(0)
                h=data[rng.integers(10,size=10)].mean(0)
                sampled.append(((h@inv(a))*passes).sum()-1)
            lo,hi=np.quantile(sampled,[.025,.975])
            # Synthetic separable inputs propagated through held-out empirical channels.
            # GHZ |00000>: Z definite, X uniform. Cluster |+0+0+>: even
            # setting definite, odd uniform. Neither can certify GME.
            controls=[]
            for i,a in enumerate(mats):
                test=np.stack((a[0],a.mean(0)))
                controls.append(((test@inv(np.delete(mats,i,0).mean(0)))*passes).sum()-1)
            rows.append(dict(family=family,model=label,mean=scores.mean(),sd=scores.std(ddof=1),
                             low=lo,high=hi,pooled_negative_mass=np.maximum(-q.mean(0),0).sum()/2,
                             control_mean=np.mean(controls),control_max=max(controls),
                             control_exceeds_half=sum(x>.5 for x in controls),certification='none'))
    return pd.DataFrame(rows)


def archived():
    mats=matrices()
    for name,df in [('spectator',spectator()),('joint_errors',correlations(mats.mean(0))),
                    ('validation',folds(mats)),('processed_sensitivity',mitigation(mats))]:
        df.to_csv(OUT/(name+'.csv'),index=False,mode='x')


def load_stage(stage):
    seen=set()
    frozen=read(OUT/(stage+'.json'))
    data=[]
    for i,block in enumerate(frozen['blocks'],1):
        uid,seconds,h=err.verify(RAW/stage/f'run_{i:02}',block,seen,settings=len(block['order']))
        data.append((uid,seconds,h))
    check(len(seen)==10,'incomplete')
    return data


def ref_stats(data):
    rows=[]
    for uid,seconds,h in data:
        row=dict(job_id=uid,seconds=seconds)
        for root,slot,sign in product('01','OPS','pm'):
            v=lambda x:np.mean([q5(h[f'R{root}{leaf}_{slot}{x}{sign}']) for leaf in '01'])
            row[root+slot+sign]=v('X')-v('Y')
        rows.append(row)
    df=pd.DataFrame(rows)
    df['phase']=df['0Op']-df['0Om']
    df['balanced']=(df['0Op']+df['0Om'])/2
    stats=pd.DataFrame([dict(metric=k,**interval(df[k],.975 if k in ('phase','0Op') else .95))
                        for k in df.columns[2:]])
    return df,stats


def transfer(data,a):
    rows=[]
    for uid,_,h in data:
        errors=[]
        for name,counts in h.items():
            ideal=np.zeros(32)
            for leaf in ([int(name[2])] if name[5]=='Z' else [0,1]):
                for target in [0,1]:
                    ideal[int(name[1])+8*leaf+16*target]=1
            ideal/=ideal.sum()
            obs=distribution(counts)
            errors.append([abs(ideal@model-obs).sum()/2 for model in (np.eye(32),independent(a),a)])
        rows.append(dict(job_id=uid,**dict(zip(['raw','product','full'],np.mean(errors,axis=0)))))
    return pd.DataFrame(rows)
