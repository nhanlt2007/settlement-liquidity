"""Development replay across all eight scenarios and both cost and safety axes."""
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
from pathlib import Path
import sys
import numpy as np
from v13.data import ROOT,CASES
from v19.model import base,features,allowance,floor
from v18.search import simulate
from v19.cache import DEV
from v5.audit import write

BASES = list(product((.72,.86,1.,1.14,1.3),(.5,1.),(.15,.45),(.0,.12)))
PROFILES = [(.25,.65,.25,.2,0.),(0.,0.,0.,0.,0.),(.6,.3,.4,.4,.2),
            (.4,-.6,.65,.25,.4),(.8,-.4,.3,.2,0.),(-.45,-.7,.45,.15,.1),
            (1.3,1.,.4,.3,0.)]
GUARDS = [(t,*s,l) for t,s,l in product(
    (4e-6,8e-6,1.2e-5,1.8e-5,2.5e-5,4e-5,6e-5,.0001,.00018,.00035,.0006),
    PROFILES,(1.,.2))]
REFINE_BASES = list(product((.8,.93,1.06,1.19,1.32),(.75,1.),(.25,.4,.55),(-.12,)))
REFINE_GUARDS = [(t,*s,l) for t,s,l in product(
    (6e-6,9e-6,1.1e-5,1.35e-5,1.6e-5,1.9e-5,2.2e-5,2.6e-5,3.2e-5,5e-5,.00012,.00024),
    ((.35,.65,.25,.2,.15),(.65,.8,.45,.3,.05),(.85,.55,.5,.35,-.2),
     (.5,1.,.7,.35,.1),(.2,.35,.5,.25,-.2),(1.,1.2,.5,.2,0.)),(.1,.35))]
KEYS = 'mult blend weight tilt tail stress cluster level pad width late'.split()


def benchmark():
    cohorts = []
    for path,n in [('v16/results/test/comparisons.csv',120),('v16/results/confirm/summary.csv',120),
                   ('v17/results/test/summary.csv',150),('v18/results/test/summary.csv',180)]:
        with (ROOT/path).open() as f:
            cohorts.append((n,{r['case']:r for r in csv.DictReader(f) if r['method']=='MSE'}))
    return {c:{k:sum(n*float(rows[c][k]) for n,rows in cohorts)/len(DEV)
               for k in ('cost','regret')} for c in CASES}


def evaluate(job):
    folder,c,refine = job
    bases,guards = (REFINE_BASES,REFINE_GUARDS) if refine else (BASES,GUARDS)
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = (f[k] for k in ('p','x','y'))
    f = features(p,x)
    ctx = f[1]
    lows = np.stack([base(p,f,*s).reshape(y.shape) for s in bases])
    lows = np.ascontiguousarray(lows.transpose(2,0,1),dtype=np.int16)
    oracle = np.minimum.reduce([q+12*np.maximum(y-q,0) for q in range(66)])
    rows = []
    for g in guards:
        r = dict(zip(KEYS[4:],g,strict=True))
        tau = allowance(ctx,r)
        high = floor(p,tau)
        last = high if r['late']==1 else floor(p,tau*r['late'])
        q,repeats,risk = simulate(y,lows,high,last,p)
        cost = q+12*np.maximum(y-q,0)
        regret = (cost-oracle)/np.maximum(1,oracle)
        for j,b in enumerate(bases):
            rows.append(dict(case=c,**dict(zip(KEYS,b+g,strict=True)),cost=cost[j].mean(),
                             regret=regret[j].mean(),repeats=repeats[j],risk=risk[j]))
    return rows


if __name__=='__main__':
    folder,out = map(Path,sys.argv[1:3])
    refine = '--refine' in sys.argv
    rows = []
    with ProcessPoolExecutor(4) as pool:
        for c,part in zip(CASES,pool.map(evaluate,[(folder,c,refine) for c in CASES]),strict=True):
            rows.extend(part)
            print(c,len(part),flush=True)
    write(out,'refine' if refine else 'grid',rows)
