"""Follow-up design on V22 archives only, after analysis of the first V23 cohort."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES
from v23.search import benchmark
from v23.model import expected
from v23.direct import actions,play

GRID = [dict(beta=b,tau=t,scale=s) for b in (0,.06,.13,.22,.32,.45)
        for t in (1e-6,2e-6,4e-6,6e-6) for s in (.72,.9,1.,1.15)]


def trial(job):
    folder,c = job
    ref = benchmark()[c]
    with np.load(folder/f'plan_{c}.npz') as f:
        g,y,p = f['group'],f['y'],f['p']
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    loss = expected(p)
    rows = []
    for i,config in enumerate(GRID):
        low,hi = actions(p,g,**config,loss=loss)
        base = low.reshape(y.shape)
        q,n = play(y,base,hi.reshape(y.shape))
        cost = q+12*np.maximum(y-q,0)
        regret = (cost-oracle)/np.maximum(1,oracle)
        repeat = int(((y>q)&(n>0)).sum())
        risk = p[np.arange(len(g)),q.ravel()][n.ravel()>0].sum()
        rows.append(dict(case=c,id=i,cost=cost.mean(),regret=regret.mean(),
                         dc=cost.mean()/ref['cost']-1,dr=regret.mean()/ref['regret']-1,
                         repeats=repeat,risk=risk,extra=(q-base).mean()))
    return rows


def tune(folder,out):
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(trial,[(folder,c) for c in CASES]))
    write(out,'direct_search',sum(rows,[]))
    scores = []
    for i,items in enumerate(zip(*rows,strict=True)):
        worst = [max(r['dc'],r['dr']) for r in items]
        scores.append(dict(id=i,**GRID[i],passes=sum(x<0 and not r['repeats'] for x,r in zip(worst,items)),
                           repeats=sum(r['repeats'] for r in items),risk=sum(r['risk'] for r in items),
                           worst=max(worst),dc=np.mean([r['dc'] for r in items]),dr=np.mean([r['dr'] for r in items]),
                           extra=np.mean([r['extra'] for r in items])))
    write(out,'direct_rank',scores)
    valid = [r for r in scores if not r['repeats'] and r['risk']<=.5 and r['dr']<0]
    best = min(valid,key=lambda r:(-r['passes'],r['worst']+3*r['dc']+.35*r['dr'],r['id']))
    print(best)
    (out/'direct.json').write_text(json.dumps(GRID[best['id']],indent=2)+'\n')


if __name__=='__main__':
    tune(*map(Path,sys.argv[1:]))
