"""Offline paired analysis, with one independent contrast per job."""
from math import sqrt

import numpy as np
import pandas as pd
from scipy.stats import t

from src.lagrange_errors import OUT, RAW, LAYOUT, SHOTS, check, read, verify, estimate_witness


def wilson(p,n):
    z = 1.959963984540054
    center = p+z*z/(2*n)
    radius = z*sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [(center+s*radius)/(1+z*z/n) for s in (-1,1)]


def block_values(hists):
    assignment = np.zeros((32,32))
    for i in range(32):
        for k,v in hists[f'input_{i:05b}'].items():
            assignment[i,int(k,2)] = v/SHOTS
    check(np.allclose(assignment.sum(axis=1),1),'assignment normalization')
    even = [i for i in range(32) if i.bit_count()%2==0]
    row = {}
    for arm in ('base','idle','pair','model'):
        if arm=='model':
            pz = assignment[[0,31]].mean(axis=0)[[0,31]].sum()
            px = assignment[even].mean(axis=0)[even].sum()
        else:
            e = estimate_witness(hists[arm+'_Z'],hists[arm+'_X'],5)
            pz,px = e.p_z,e.p_x
        row.update({arm+'_Z':pz,arm+'_X':px,arm+'_W':pz+px-1})
    for k in ('Z','X','W'):
        for label,a,b in [('time','base','idle'),('driven','idle','pair'),
                          ('combined','base','pair'),('residual','model','base')]:
            row[label+'_'+k] = row[a+'_'+k]-row[b+'_'+k]
        row['spam_'+k] = 1-row['model_'+k]
    return row,assignment


def analyze():
    frozen = read(OUT/'preflight.json')
    rows,matrices,seen = [],[],set()
    for i,block in enumerate(frozen['blocks'],1):
        uid,seconds,hists = verify(RAW/f'block_{i:02}',block,seen)
        row,matrix = block_values(hists)
        rows.append(dict(block=i,job_id=uid,seconds=seconds,**row))
        matrices.append(matrix)
    check(len(seen)==10,'incomplete')
    df = pd.DataFrame(rows)
    stats=[]
    for col in df.columns[3:]:
        level = .975 if col in ('time_W','driven_W') else .95
        mu,sd = df[col].mean(),df[col].std(ddof=1)
        radius = t.ppf((1+level)/2,9)*sd/sqrt(10)
        stats.append(dict(metric=col,mean=mu,sd=sd,level=level,low=mu-radius,high=mu+radius))
    avg = np.mean(matrices,axis=0)
    rates=[]
    for bit,q in enumerate(LAYOUT):
        for x in (0,1):
            ix = ((np.arange(32)>>bit)&1)==x
            rate = avg[ix][:,~ix].sum()/16
            lo,hi = wilson(rate,16*10*SHOTS)
            rates.append(dict(qubit=f'QB{q+1}',prepared=x,error=rate,low=lo,high=hi))
    return df,pd.DataFrame(stats).set_index('metric'),pd.DataFrame(rates),avg


def plot(stats,rates,avg):
    import matplotlib.pyplot as plt
    fig,(a,b) = plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for x,color in [(0,'#006d77'),(1,'#be4d17')]:
        r = rates[rates.prepared==x].sort_values('qubit')
        a.errorbar(np.arange(5)+.12*(2*x-1),100*r.error,
                   yerr=[100*(r.error-r.low),100*(r.high-r.error)],
                   fmt='o',color=color,capsize=4,label=f'{x} → {1-x}')
    a.set(xticks=range(5),xticklabels=list(r.qubit),ylabel='Error (%)',
          title='Basis-state SPAM · Wilson 95%')
    a.legend()
    r = stats.loc[['time_W','driven_W','combined_W']]
    b.errorbar(r['mean']*100,[2,1,0],xerr=100*(r['mean']-r.low),fmt='o',color='#14577a',capsize=5)
    b.axvline(0,color='gray',ls=':')
    b.set(yticks=[2,1,0],yticklabels=['Time','Driven','Combined'],ylim=(-.6,2.6),
          xlabel='Witness loss (percentage points)',title='Paired intervals · 97.5%, 97.5%, 95%')
    return fig


def matrix_plot(avg):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm
    fig,ax = plt.subplots(figsize=(7,5),layout='constrained')
    im = ax.imshow(avg,norm=LogNorm(vmin=1/5120,vmax=1),cmap='viridis')
    ax.set(title='LAGRANGE · conditional assignment probabilities',
           xlabel='Recorded integer (c4…c0)',ylabel='Prepared integer (q4…q0)')
    fig.colorbar(im,ax=ax,label='Probability (white = zero)')
    return fig


def export():
    df,stats,rates,avg = analyze()
    df.to_csv(OUT/'blocks.csv',index=False,mode='x')
    stats.to_csv(OUT/'contrasts.csv',mode='x')
    rates.to_csv(OUT/'spam.csv',index=False,mode='x')
    pd.DataFrame(avg).to_csv(OUT/'assignment.csv',mode='x')
    plot(stats,rates,avg).savefig(OUT/'contrasts.png',dpi=150)
    matrix_plot(avg).savefig(OUT/'assignment.png',dpi=150)
