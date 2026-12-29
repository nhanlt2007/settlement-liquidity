"""Cost and risk coefficients for the multiple-choice integer program."""
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import ROOT,CASES
from v16.search import countdown
from v19.search import benchmark as prior_benchmark
from v19.cache import DEV as OLD
from v20.cache import DEV
from v20.model import plans,reduce_extra,CELLS

CUTS = np.arange(0,81)


def benchmark():
    prev = prior_benchmark()
    with (ROOT/'v19/results/test/summary.csv').open() as f:
        newer = {r['case']:r for r in csv.DictReader(f) if r['method']=='MSE'}
    return {c:{k:(prev[c][k]*len(OLD)+float(newer[c][k])*200)/len(DEV)
               for k in ('cost','regret')} for c in CASES}


def evaluate(job):
    folder,c = job
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = (f[k] for k in ('p','x','y'))
    low,normal,late,c0,c1 = plans(p,x)
    n = countdown(y,low)
    ix = np.flatnonzero(n)
    y = y.ravel()
    guard = np.where(n[ix]<=5,late[ix],normal[ix])
    cell = np.where(n[ix]<=5,c1[ix],c0[ix])
    assert np.all(y[ix]<=guard), 'HYBRID repeat invalidates the fixed-state reduction'
    q = low.copy()
    q[ix] = guard
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    cost = q+12*np.maximum(0,y-q)
    den = np.maximum(1,oracle)
    ref = benchmark()[c]
    base = dict(case=c,cost=cost.mean(),regret=((cost-oracle)/den).mean(),
                mse_cost=ref['cost'],mse_regret=ref['regret'],protected=len(ix))
    def sums(z):
        return np.bincount(cell,weights=z,minlength=CELLS)
    rows = []
    days = np.bincount(cell,minlength=CELLS)
    for cut in CUTS:
        action = reduce_extra(low[ix],guard,cut)
        saved = guard-action
        # Coefficients are exact for zero repeats. Unsafe choices are
        # flagged, never counted as valid policy costs.
        unsafe = sums(action<y[ix])
        risk = sums(p[ix,action])
        sc,sr = sums(saved)/len(y),sums(saved/den[ix])/len(y)
        for k in range(CELLS):
            rows.append(dict(case=c,cut=cut,cell=k,days=days[k],unsafe=int(unsafe[k]),
                             risk=risk[k],saving=sc[k],regret_saving=sr[k]))
    return base,rows


if __name__=='__main__':
    folder,out = map(Path,sys.argv[1:])
    bases,rows = [],[]
    with ProcessPoolExecutor(3) as pool:
        for base,part in pool.map(evaluate,[(folder,c) for c in CASES]):
            bases.append(base)
            rows.extend(part)
            print(base['case'],flush=True)
    write(out,'development',bases)
    write(out,'grid',rows)
