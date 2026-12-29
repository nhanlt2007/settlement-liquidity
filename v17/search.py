"""Joint development sweep. Both historical V16 cohorts are development-only."""
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from itertools import product
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES,ROOT
from v17.cache import DEV
from v17.model import calibrate,simulate,options,base,objectives,UNITS,safety_floor

BASE = list(product((.85,.95,1.),(130,155,180,210,250,300)))
GUARD = list(product((.00015,.0003,.0006,.0009,.0012,.0018,.0024,.003,.004,.006,.009),
                     (0.,1.),(0.,.55),(0.,.6),(0.,.55)))
KEYS = ('alpha','price','budget','tilt','cal','pad','stress','cap','ceiling','late')


def reference():
    def read(path):
        with (ROOT/'v16/results'/path).open() as f:
            return {r['case']:r for r in csv.DictReader(f) if r['method']=='MSE'}
    cohorts = [read('test/comparisons.csv'),read('confirm/summary.csv')]
    return {c:{k:np.mean([float(data[c][k]) for data in cohorts]) for k in ('cost','regret')} for c in CASES}


def sweep(job):
    folder,case,scale,refine = job
    with np.load(folder/f'{case}.npz') as f:
        p,y,l,m,ctx = (f[k] for k in ('p','y','loss','mean','ctx'))
    obj = objectives((l,p,m,None))
    lows = np.stack([base(obj,p,*spec,.55) for spec in BASE]).reshape(len(BASE),len(DEV),240)
    oracle = (np.arange(66)+12*np.maximum(y[:,:,None]-np.arange(66),0)).min(2)
    rows = []
    if refine:
        grid = product((.0004,.0007,.001,.0013,.0016,.002,.0024,.003),
                       (1.,),(0.,.7),(0.,.6,1.2),(5,10))
    else:
        grid = product(sorted(set(r[0] for r in GUARD)),(0.,.55),(0.,.6),(0.,.55),(0,))
    if refine=='floor':
        grid = product((.002,.003,.004,.006,.009), (1.,),(0.,),(.0,.6,1.2),(5,10))
    if refine=='protect':
        grid = product((.002,.004,.006,.009),(1.,),(0.,),(0.,.6),(5,10))
    for budget,cal,pad,stress,cap in grid:
        args = dict(budget=budget,cal=cal,pad=pad,stress=stress,tilt=1.,cap=cap)
        choices,weight,adj = options(p,m,ctx,scale,args)
        ceilings = (.00008,.00012,.00016,.0002) if refine=='floor' else (0.,)
        if refine=='protect':
            ceilings = (.00006,.00008,.0001,.00012)
        for tilt,ceiling,late in product((0.,1.),ceilings,(1e-6,5e-6) if refine=='protect' else (1e-5,)):
            floor = safety_floor(p,dict(ceiling=ceiling,late=late))
            # Share the daily distributions across candidates with different bases.
            n = len(DEV)
            state = np.zeros((len(BASE),n),int)
            bank = np.zeros_like(state)
            q = lows.copy()
            risk = np.zeros(len(BASE))
            failed = np.zeros(len(BASE),int)
            over = np.zeros(len(BASE),int)
            from v17.model import step
            for t in range(240):
                a,i = np.nonzero(state)
                if len(i):
                    idx = i*240+t
                    w = weight[idx] if tilt else np.ones(len(i))
                    high,spent = step(choices[idx],w,state[a,i],bank[a,i],tilt,cap,
                                      None if floor is None else floor[idx])
                    action = np.maximum(high,q[a,i,t])
                    q[a,i,t] = action
                    prob = adj[idx,action]
                    risk += np.bincount(a,weights=prob,minlength=len(BASE))
                    over += np.bincount(a[prob>spent*budget/UNITS+1e-12],minlength=len(BASE))
                    bank[a,i] -= spent
                miss = q[:,:,t]<y[:,t]
                failed += ((state>0)&miss).sum(1)
                state = np.where(miss,29,np.maximum(0,state-1))
                bank = np.where(miss,UNITS,bank)
            cost = q+12*np.maximum(y-q,0)
            reg = (cost-oracle)/np.maximum(1,oracle)
            for j,(alpha,price) in enumerate(BASE):
                rows.append(dict(case=case,alpha=alpha,price=price,**dict(args,tilt=tilt,ceiling=ceiling,late=late),
                                 cost=cost[j].mean(),regret=reg[j].mean(),repeats=failed[j],
                                 overspend=over[j],risk=risk[j]/n))
    return rows


def main(folder,out,refine=False):
    scales,details = [],[]
    for c in CASES:
        with np.load(folder/f'{c}.npz') as f:
            factors,rows = calibrate(f['p'],f['y'].ravel(),f['ctx'])
            details.extend(dict(case=c,**r) for r in rows)
            scales.append(factors)
    # Pool only populated groups, weighting each by development sample size.
    weights = np.array([[r['days'] for r in details if r['case']==c][:5] for c in CASES])
    scale = np.exp((np.log(scales)*weights).sum(0)/weights.sum(0))
    write(out,'calibration',details)
    (out/'development.json').write_text(json.dumps(dict(scale=scale.tolist(),reference=reference()),indent=2)+'\n')
    rows = []
    with ProcessPoolExecutor(4) as pool:
        for c,part in zip(CASES,pool.map(sweep,[(folder,c,scale,refine) for c in CASES]),strict=True):
            print(c,len(part),flush=True)
            rows.extend(part)
    write(out,'protect' if refine=='protect' else 'floor' if refine=='floor' else 'refine' if refine else 'search',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),'protect' if '--protect' in sys.argv else 'floor' if '--floor' in sys.argv else '--refine' in sys.argv)
