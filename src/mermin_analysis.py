"""Offline context checks and outputs for the two disjoint Mermin datasets."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import t

from src.ghz5_mermin import OUT, SIGNS, BOUND, SHOTS, audit
from src.final_tomography import save


def contexts(tables, settings=SIGNS):
    """Compare every accessible parity moment across pairs of remote settings."""
    parity = np.array([[(-1)**((i & mask).bit_count()) for i in range(32)]
                       for mask in range(32)])
    moments={}
    for s in settings:
        counts=np.array([[h[s].get(format(i,'05b'),0) for i in range(32)] for h in tables])
        moments[s]=counts @ parity.T / SHOTS
    rows=[]
    for a,b in combinations(settings,2):
        same=sum(1<<j for j in range(5) if a[j]==b[j])
        for mask in range(1,31):
            if mask & same != mask:
                continue
            d=moments[a][:,mask]-moments[b][:,mask]
            rows.append(dict(first=a,second=b,subset=''.join(str(j) for j in range(5) if mask>>j&1),
                             difference=d.mean(),se=d.std(ddof=1)/np.sqrt(len(d))))
    frame=pd.DataFrame(rows)
    # Constant differences have no estimated sampling variance. Flag separately.
    frame['p']=2*t.sf(abs(frame.difference)/frame.se.replace(0,np.nan),len(tables)-1)
    frame['degenerate']=frame.se==0
    frame=frame.sort_values('p',ignore_index=True)
    frame['holm']=np.minimum(1,np.maximum.accumulate(frame.p.fillna(1)*np.arange(len(frame),0,-1)))
    return frame


def plot(rows):
    import matplotlib.pyplot as plt
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for panel in (ax,bx):
        panel.errorbar(rows.run,rows.score,yerr=[rows.score-rows.lower95,np.zeros(len(rows))],
                       capsize=3,fmt='o',color='#12687c',label='Score and 95% lower limit')
        panel.axhline(BOUND,ls='--',color='#ba4915',label='Biseparable limit')
        panel.set(xticks=rows.run,xlabel='Job',ylabel='Mermin score')
    ax.axhline(4,ls=':',color='black',label='Local limit')
    ax.axhline(16,ls=':',color='gray',label='Ideal GHZ+')
    ax.set(ylim=(3,17),title='Five-party Mermin test')
    ax.legend(fontsize=8,loc='center')
    bx.set(title='Threshold detail')
    return fig


def export(retrospective):
    rows,summary,tables=audit(retrospective)
    folder=OUT/('retrospective' if retrospective else 'prospective')
    folder.mkdir(exist_ok=False)
    df=pd.DataFrame(rows)
    diagnostics=contexts(tables)
    df.to_csv(folder/'runs.csv',index=False)
    diagnostics.to_csv(folder/'contexts.csv',index=False)
    if not retrospective:
        summary['execution_seconds']=df.seconds.sum()
    save(folder/'summary.json',summary)
    fig=plot(df)
    fig.suptitle(folder.name.capitalize()+' · LAGRANGE')
    fig.savefig(folder/'violation.png',dpi=150)
    print(summary)
    print(len(diagnostics),diagnostics.degenerate.sum(),(diagnostics.holm<.05).sum())
    print(diagnostics.head(2))
