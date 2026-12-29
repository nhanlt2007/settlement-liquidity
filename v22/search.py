"""Replay the full decision sequence before selecting on development only."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES,ROOT
from v21.search import benchmark as prior
from v22.cache import FIT,TUNE,DEV
from v22.model import constrain,simulate,GUARD,initial_limits
from v21.model import BASE

GRID = [dict(beta=b,penalty=l,cap=t,late=d) for b in (0,.12,.25,.38,.5)
        for l in (2000,25000) for t in (4e-6,9e-6,1.3e-5,2e-5,3e-5,5e-5,8e-5,.0003,.001)
        for d in (0,2)]


def benchmark():
    with (ROOT/'v21/results/test/summary.csv').open() as f:
        new = {r['case']:r for r in csv.DictReader(f) if r['method']=='MSE'}
    old = prior()
    return {c:{k:(old[c][k]*len(FIT)+float(new[c][k])*len(TUNE))/len(DEV)
               for k in ('cost','regret')} for c in CASES}


def score(job):
    folder,c,ref = job
    tables = np.load(folder/'tables.npy',mmap_mode='r')
    with np.load(folder/f'plan_{c}.npz') as f:
        g,opt,y,p = f['group'],f['q'],f['y'],f['p']
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    sums = np.zeros((6,len(tables)))
    row = np.arange(len(y))[:,None]*240
    col = np.arange(len(tables))
    bounds = np.full((len(tables),24,3),len(GUARD)-1,int)
    for t,q,n in simulate(y,g,opt,tables):
        z = y[:,t,None]
        cost = q+12*np.maximum(z-q,0)
        v = oracle[:,t,None]
        i = row+t
        failed,j = np.nonzero((z>q)&(n>0))
        r = i[failed,0]
        safe = (opt[r,len(BASE):]>=z[failed]).sum(1)-1
        np.minimum.at(bounds,(j,g[r],(n[failed,j]-1)//10),safe)
        base = opt[i,tables[col,t,g[i],0]]
        sums += np.array([a.sum(0) for a in (cost,(cost-v)/np.maximum(1,v),
                                              (z>q)&(n>0),(n>0)*p[i,q],q-base,n>0)])
    return [dict(case=c,id=i,cost=cost/y.size,regret=regret/y.size,dc=cost/y.size/ref['cost']-1,
                 dr=regret/y.size/ref['regret']-1,repeats=int(repeats),risk=risk,
                 extra=extra/y.size,protected=int(guards))
            for i,(cost,regret,repeats,risk,extra,guards) in enumerate(sums.T)],bounds


def rank(rows):
    ranks = []
    for i,trial in enumerate(zip(*rows,strict=True)):
        worst = [max(r['dc'],r['dr']) for r in trial]
        ranks.append(dict(id=i,**GRID[i],passes=sum(v<0 and not r['repeats'] for v,r in zip(worst,trial)),
                          repeats=sum(r['repeats'] for r in trial),risk=sum(r['risk'] for r in trial),
                          extra=float(np.mean([r['extra'] for r in trial])),worst=max(worst),
                          mean=float(np.mean(worst)),dc=float(np.mean([r['dc'] for r in trial])),
                          dr=float(np.mean([r['dr'] for r in trial]))))
    return ranks


def select(ranks):
    def pick(budget):
        candidates = [r for r in ranks if r['repeats']==0 and r['risk']<=budget and (budget==2 or r['extra']<=1.43)]
        return min(candidates,key=lambda r:(-r['passes'],r['worst']+3*r['dc']+.35*r['dr'],r['id']))
    return dict(V22=pick(5.5),SAFE=pick(2.),LEAN=pick(16.))


def main(folder,out):
    fit = json.loads((folder/'fit.json').read_text())
    refs = benchmark()
    history = []
    specs = [dict(s,limits=initial_limits(s).tolist()) for s in GRID]
    with ProcessPoolExecutor(3) as pool:
        for step in range(4):
            np.save(folder/'tables.npy',np.stack([constrain(fit['stats'],s) for s in specs]))
            rows,bounds = zip(*pool.map(score,[(folder,c,refs[c]) for c in CASES]))
            ranks = rank(rows)
            history.extend(dict(step=step,**r) for r in ranks)
            print(step,select(ranks),flush=True)
            if step==0:
                original = min(ranks,key=lambda r:r['worst'])
                write(out,'unconstrained',sum(rows,[]))
            if not any(r['repeats'] for r in ranks) or step==3:
                break
            for s,limit in zip(specs,np.minimum.reduce(bounds),strict=True):
                s['limits'] = np.minimum(s['limits'],np.maximum(0,limit)).tolist()
    write(out,'search',sum(rows,[]))
    write(out,'ranking',history)
    models = {k:specs[v['id']] for k,v in select(ranks).items()}
    models['OPEN'] = GRID[original['id']]
    frozen = dict(**fit,development=DEV,fit_paths=len(FIT),cases=CASES,models=models)
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
