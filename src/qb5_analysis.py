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
    frozen=read(OUT/('references.json' if stage=='references' else 'paired_live.json'))
    data=[]
    for i,block in enumerate(frozen['blocks'],1):
        uid,seconds,h=err.verify(RAW/stage/f'run_{i:02}',block,seen,settings=len(block['order']),calibration=frozen['calibration'])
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


def reference_detail(data):
    rows=[]
    for root,leaf in product('01',repeat=2):
        for slot,axis,sign in [*product('OPS','XY','pm'),('N','Z','p')]:
            k=f'R{root}{leaf}_{slot}{axis}{sign}'
            rows.append(dict(context=k,**interval([q5(d[k]) for _,_,d in data])))
    return pd.DataFrame(rows)


def reference_export():
    data=load_stage('references')
    df,stats=ref_stats(data)
    valid=transfer(data,matrices().mean(0))
    for label,table in [('reference_jobs',df),('reference_intervals',stats),
                        ('reference_detail',reference_detail(data)),('transfer',valid)]:
        table.to_csv(OUT/(label+'.csv'),index=False,mode='x')
    print(df.seconds.sum(),stats.round(5),valid.mean(numeric_only=True))


def paired_stats(data):
    from src.mermin_analysis import contexts
    rows=[]
    diagnostics={}
    for arm in 'BF':
        tables=[{k[1:]:h for k,h in d.items() if k.startswith(arm)} for _,_,d in data]
        for (uid,cost,_),h in zip(data,tables):
            value,_=mer.score({k:h[k] for k in mer.SIGNS})
            def average(axis):
                return np.mean([q5(v) for k,v in h.items() if k[3:]==axis+'X'])
            rows.append(dict(arm=arm,job_id=uid,job_seconds=cost,delta=average('X')-average('Y'),
                             M=value,lower95=value-mer.penalty(1)))
        diagnostics[arm]=contexts(tables,settings=sorted(tables[0]))
    df=pd.DataFrame(rows)
    base,candidate=(df[df.arm==arm].reset_index(drop=True) for arm in 'BF')
    stat=[]
    for name,x in [('baseline',base.delta),('candidate',candidate.delta),
                   ('abs_reduction',base.delta.abs()-candidate.delta.abs()),
                   ('score_change',candidate.M-base.M)]:
        stat.append(dict(metric=name,**interval(x),one_sided_lower=x.mean()-t.ppf(.95,9)*x.std(ddof=1)/np.sqrt(10)))
    return df,pd.DataFrame(stat),diagnostics


def paired_export():
    import matplotlib.pyplot as plt
    from statistics import mean, stdev
    df,stats,checks=paired_stats(load_stage('paired'))
    df.to_csv(OUT/'paired_jobs.csv',index=False,mode='x')
    stats.to_csv(OUT/'paired_stats.csv',index=False,mode='x')
    summary=[]
    for arm,diag in checks.items():
        check(len(diag)==2880,'context set')
        diag.to_csv(OUT/f'contexts_{arm}.csv',index=False,mode='x')
        sel=df[df.arm==arm]
        scores=sel.M.tolist()
        summary.append(dict(arm=arm,mean=mean(scores),sd=stdev(scores),
                            margin=(mean(scores)-mer.BOUND)/stdev(scores),
                            pooled_lower95=mean(scores)-mer.penalty(10),
                            individual_passes=int(sum(sel.lower95>mer.BOUND)),
                            holm_flags=int(sum(diag.holm<.05)),degenerate=int(diag.degenerate.sum())))
    result=pd.DataFrame(summary)
    result.to_csv(OUT/'paired_summary.csv',index=False,mode='x')
    z=stats.set_index('metric')
    ok=(z.loc['baseline','mean']>0 and z.loc['abs_reduction','one_sided_lower']>0
        and z.loc['score_change','one_sided_lower']>-.5 and summary[1]['pooled_lower95']>mer.BOUND)
    print(result.to_string(index=False),stats.to_string(index=False),ok,df.job_seconds.sum()/2)
    fig,axes=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
    for ax,col,title,reference in zip(axes,['delta','M'],['QB5 X contrast by QB4 basis','Five-party Mermin score'],[0,mer.BOUND]):
        matrix=df.pivot(index='job_id',columns='arm',values=col)[['B','F']].to_numpy()
        ax.plot([0,1],matrix.T,'o-',alpha=.5,color='#166071')
        ax.plot([0,1],matrix.mean(axis=0),'o-',lw=3,color='#bd4d14',label='Mean')
        ax.axhline(reference,color='gray',ls=':',label='Zero' if col=='delta' else 'Biseparable limit')
        ax.set(xticks=[0,1],xticklabels=['Baseline','Fenced'],title=title,xlim=(-.25,1.25))
        ax.legend(fontsize=8)
    fig.savefig(OUT/'paired.png',dpi=150)
    plt.close(fig)


def reference_plot():
    import matplotlib.pyplot as plt
    df=pd.read_csv(OUT/'reference_intervals.csv').set_index('metric')
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained',sharey=True)
    for root,ax in enumerate(axes):
        for i,phase in enumerate(('p','m')):
            y=df.loc[[f'{root}{slot}{phase}' for slot in 'OPS']]
            ax.errorbar(np.arange(3)+.12*(i-.5),y['mean'],y['mean']-y.low,fmt='o',capsize=4,
                        label=['Normal','Reversed'][i],color=['#006d77','#b4511c'][i])
        ax.axhline(0,color='gray',ls=':')
        ax.set(xticks=[0,1,2],xticklabels=['CZ overlap','Parallel','Sequential'],title=f'QB3 prepared {root}')
        ax.legend(fontsize=8)
    axes[0].set_ylabel('QB5 marginal, QB4 X minus Y')
    fig.savefig(OUT/'reference.png',dpi=150)
    plt.close(fig)
