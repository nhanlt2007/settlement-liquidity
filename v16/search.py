"""Screen on development data. A first repeat disqualifies a candidate immediately."""
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import ROOT,CASES
from v16.model import DEV,objectives,base,hazard,phase

KEYS = ('alpha','price','tail','stress','pad','tilt','decay')
BASES = list(product((.8,.9,.95,1.),(120,140,155,165,180,200,220)))
GUARDS = list(product((3e-5,5e-5,7e-5,8e-5,.0001,.00013,.00016),
                      (0.,.6,1.1,1.5,1.9),(0.,.6),(0.,.45),(-.35,0.,.35,.7)))


# A second grid concentrates on cost-oriented bases and protective schedules
# that taper in the first ten days, including higher stress tolerances.
REFINE_BASES = list(product((.95,.98,1.),(125,135,145,155,165,175)))
REFINE_GUARDS = list(product((.00011,.00013,.00015,.00017,.00019),
                            (.35,.55,.75,.95,1.15,1.35),(-.35,0.),(.2,.45,.7),(-.65,-.45,-.25,-.1)))
REFINE_GUARDS = [r for r in REFINE_GUARDS if r not in GUARDS]


def references():
    with (ROOT/'v15/results/benchmark.csv').open() as f:
        rows = list(csv.DictReader(f))
    for case in CASES:
        with (ROOT/f'v15/results/test/{case}/by_seed.csv').open() as f:
            for r in csv.DictReader(f):
                if r['method']=='MSE':
                    rows.append(dict(seed=r['seed'],case=case,cost=r['cost'],regret=r['regret']))
    assert sorted((int(r['seed']),r['case']) for r in rows)==sorted((s,c) for s in DEV for c in CASES)
    return rows


def countdown(y,low):
    # Until the first repeat, every guarded day is covered. This gives the
    # exact first-failure test and exact costs for all surviving candidates.
    state = np.zeros(y.shape,dtype=np.int8)
    low = low.reshape(y.shape)
    for i in range(1,240):
        prev = state[:,i-1]
        state[:,i] = np.where(prev>0,prev-1,29*(low[:,i-1]<y[:,i-1]))
    return state.ravel()


def evaluate(job):
    folder,case,refine = job
    bases,guards = (REFINE_BASES,REFINE_GUARDS) if refine else (BASES,GUARDS)
    with np.load(folder/f'{case}.npz') as f:
        loss,p,y,mean,ctx = (f[k] for k in ('loss','p','y','mean','ctx'))
    obj = objectives((loss,p,mean,None))
    target = y.ravel()
    oracle = (np.arange(66)+12*np.maximum(0,target[:,None]-np.arange(66))).min(1)
    scale = 1/np.maximum(1,oracle)
    loc = np.arange(len(p))
    lows = [base(obj,p,a,b,.55) for a,b in bases]
    states = [countdown(y,lo) for lo in lows]
    common = np.flatnonzero(np.max(states,axis=0)>0)
    # Precompute guard actions for the union of all active dates.
    prob = p[common]
    center = mean[common]
    contexts = ctx[common]
    rows = []
    for j in range(0,len(guards),16):
        specs = guards[j:j+16]
        levels = np.stack([hazard(center,contexts,dict(zip(KEYS[2:],s))) for s in specs])
        decay = np.array([s[-1] for s in specs])[:,None]
        bands = []
        for step in (1,0,-1):
            threshold = levels*np.exp(decay*step)
            # Vectorized lower bound in the nonincreasing survival curves.
            lo,hi = np.zeros_like(levels,dtype=int),np.full(levels.shape,65)
            for _ in range(7):
                mid = (lo+hi)//2
                below = prob[np.arange(len(prob)),mid]<=threshold
                hi = np.where(below,mid,hi)
                lo = np.where(below,lo,np.minimum(hi,mid+1))
            bands.append(lo.astype(np.int16))
        bands = np.array(bands)
        for spec,low,state in zip(bases,lows,states,strict=True):
            ix = np.flatnonzero(state[common])
            idx = common[ix]
            steps = 1-phase(state[idx]).astype(int)
            high = np.maximum(low[idx],bands[steps,:,ix].T)
            failed = (high<target[idx]).any(1)
            cost = low+12*np.maximum(0,target-low)
            diff = high-cost[idx]
            avg = (cost.sum()+diff.sum(1))/len(low)
            reg = (((cost-oracle)*scale).sum()+(diff*scale[idx]).sum(1))/len(low)
            expected = p[idx,high].sum(1)/len(y)
            for i,tail in enumerate(specs):
                if not failed[i]:
                    rows.append(dict(case=case,**dict(zip(KEYS,spec+tail)),cost=avg[i],
                                     regret=reg[i],expected=expected[i]))
    return rows


def main(folder,out,refine=False):
    write(out,'benchmark',references())
    rows = []
    with ProcessPoolExecutor(3) as pool:
        for case,part in zip(CASES,pool.map(evaluate,[(folder,c,refine) for c in CASES]),strict=True):
            print(case,len(part),flush=True)
            rows.extend(part)
    write(out,'refine' if refine else 'screen',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),'--refine' in sys.argv)
