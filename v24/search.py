"""Compare full trajectories and the risk-price frontier on retired V23 paths."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v5.audit import write
from v13.data import ROOT,CASES
from v21.model import encode
from v23.model import expected
from v24.cohort import FIT,DEV,TUNE
from v24.model import GRID,solve,stage,play


def reference(case):
    refs = []
    for name,n in [('test',len(FIT)),('confirm',len(TUNE))]:
        with (ROOT/f'v23/results/{name}/summary.csv').open() as f:
            r = next(r for r in csv.DictReader(f) if r['method']=='MSE' and r['case']==case)
        refs.append(np.array([float(r['cost']),float(r['regret'])])*n)
    return sum(refs)/len(DEV)


def evaluate(job):
    folder,c = job
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = f['p'],f['x'],f['y']
    g = encode(p.reshape(-1,66),x.reshape(-1,4))[0].reshape(y.shape)
    loss = expected(p.reshape(-1,66)).reshape(*y.shape,-1)
    tables = np.load(folder/'prices.npy',mmap_mode='r')
    ref = reference(c)
    rows = []
    old = None
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    for i,s in enumerate(GRID):
        if old!=s['beta']:
            old = s['beta']
            stage_loss = stage(loss,old)
        low,q,n = play(p,stage_loss,g,y,tables[i])
        cost = q+12*np.maximum(0,y-q)
        regret = (cost-oracle)/np.maximum(1,oracle)
        risk = np.take_along_axis(p,q[...,None],axis=-1)[...,0]
        rows.append(dict(case=c,id=i,cost=cost.mean(),regret=regret.mean(),
                         dc=cost.mean()/ref[0]-1,dr=regret.mean()/ref[1]-1,
                         repeats=int(((n>0)&(y>q)).sum()),risk=risk[n>0].sum(),
                         extra=(q-low).mean(),base=low.mean(),protected=int((n>0).sum())))
    print(c,flush=True)
    return rows


def rank(rows):
    ranks = []
    for i,trial in enumerate(zip(*rows,strict=True)):
        worst = [max(r['dc'],r['dr']) for r in trial]
        ranks.append(dict(id=i,**GRID[i],passes=sum(v<0 and r['repeats']==0 for v,r in zip(worst,trial)),
                          repeats=sum(r['repeats'] for r in trial),risk=sum(r['risk'] for r in trial),
                          worst=max(worst),dc=np.mean([r['dc'] for r in trial]),
                          dr=np.mean([r['dr'] for r in trial]),extra=np.mean([r['extra'] for r in trial])))
    return ranks


def select(ranks):
    def pick(budget):
        valid = [r for r in ranks if not r['repeats'] and r['risk']<=budget]
        return min(valid,key=lambda r:(-r['passes'],r['worst']+3*r['dc']+.35*r['dr'],r['id']))
    return dict(V24=pick(.55),SAFE=pick(.2),LEAN=pick(3.),
                OPEN=min(ranks,key=lambda r:(r['worst'],r['dc'])))


def main(folder,out):
    stats = json.loads((folder/'fit.json').read_text())
    np.save(folder/'prices.npy',np.stack([solve(stats,**s) for s in GRID]))
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(evaluate,[(folder,c) for c in CASES]))
    ranks = rank(rows)
    write(out,'search',sum(rows,[]))
    write(out,'ranking',ranks)
    choices = select(ranks)
    print(choices)
    frozen = dict(development=DEV,fit_paths=len(FIT),cases=CASES,stats=stats,
                  models={k:GRID[r['id']] for k,r in choices.items()})
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
