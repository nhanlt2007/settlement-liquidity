"""Development replay across all eight scenarios and both cost and safety axes."""
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
from pathlib import Path
import sys
import numpy as np
from v13.data import ROOT,CASES
from v18.model import base,context,allowance,floor
from v18.cache import DEV
from v5.audit import write

BASES = list(product((90,120,145,170,200,235,280),(-.2,0.,.2),(.55,),(0.,)))
# Coefficients for persistent stress, clustering, low volumes and missing data.
PROFILES = [(0.,0.,0.,0.),(0.,0.,.6,.4),(.5,.5,.35,.25),(.8,.6,0.,.3),
            (1.2,1.,.4,.3),(-.45,-.6,.4,.45),(0.,.9,0.,0.),(.6,0.,-.45,0.)]
TAILS = (2e-6,5e-6,8e-6,1.5e-5,2.5e-5,4e-5,6e-5,.0001,.00016,.00025,.0004,.00065,.001,.0016)
GUARDS = [(t,*s,l) for t,s,l in product(TAILS,PROFILES,(1.,.12))]
REFINE_BASES = list(product((135,160,185,210,240),(-.12,.12),(.2,.8),(.2,.45)))
REFINE_GUARDS = [(t,*s,l) for t,s,l in product(
    (5e-6,7e-6,1e-5,1.4e-5,1.8e-5,2.2e-5,3e-5,4e-5,6e-5,.0001,.00018,.00035),
    ((.25,.65,.25,.2),(.6,.4,.4,0.),(.4,.9,.5,.15),(.9,1.,.55,.45),
     (0.,1.2,.4,.2),(-.15,.5,.7,.15)),(1.,.2))]
KEYS = 'price tilt end weight tail stress cluster level pad late'.split()


def benchmark():
    cohorts = []
    for path,n in [('v16/results/test/comparisons.csv',120),('v16/results/confirm/summary.csv',120),
                   ('v17/results/test/summary.csv',150)]:
        with (ROOT/path).open() as f:
            cohorts.append((n,{r['case']:r for r in csv.DictReader(f) if r['method']=='MSE'}))
    return {c:{k:sum(n*float(rows[c][k]) for n,rows in cohorts)/len(DEV)
               for k in ('cost','regret')} for c in CASES}


def simulate(y,lows,high,last,p):
    # Time-major arrays. All base policies share one guard schedule.
    n,t = y.shape
    q = lows.copy()
    state = np.zeros_like(q[0])
    repeats = np.zeros(len(state),int)
    risk = np.zeros(len(state))
    for i in range(t):
        a,j = np.nonzero(state)
        idx = j*t+i
        action = np.maximum(q[i,a,j],np.where(state[a,j]<=5,last[idx],high[idx]))
        q[i,a,j] = action
        risk += np.bincount(a,weights=p[idx,action],minlength=len(state))
        miss = q[i]<y[:,i]
        repeats += ((state>0)&miss).sum(1)
        state = np.where(miss,29,np.maximum(0,state-1))
    return q.transpose(1,2,0),repeats,risk


def evaluate(job):
    folder,c,refine = job
    bases,guards = (REFINE_BASES,REFINE_GUARDS) if refine else (BASES,GUARDS)
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = (f[k] for k in ('p','x','y'))
    ctx = context(p,x)
    lows = np.stack([base(p,ctx,*s).reshape(y.shape) for s in bases])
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
