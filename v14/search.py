"""Vectorized walk-forward sweep over precomputed forecasts."""
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES
from v13.model import pricing

from v14.model import objectives, mix

WEIGHTS = (.35,.5,.65,.8,.9,1.,1.1,1.25,1.4,1.6,2.,2.5)
PRICES = (40,70,100,150,200,250,300,350,450,550,700,900,1200,1800)

def trace(y,low,high,prob,loss):
    # Dimensions: configuration, path, time. Recompute state from realized misses.
    n = len(y)
    configs = len(low)
    q = np.empty((configs,n,240),dtype=np.int16)
    active = np.zeros_like(q,dtype=bool)
    remaining = np.zeros((configs,n),int)
    low,high = [v.reshape(configs,n,240) for v in (low,high)]
    for i in range(240):
        active[:,:,i] = remaining>0
        q[:,:,i] = np.where(remaining>0,high[:,:,i],low[:,:,i])
        remaining = np.where(q[:,:,i]<y[:,i],29,np.maximum(0,remaining-1))
    missed = np.cumsum(q<y,axis=2)
    windows = missed[:,:,29:].copy()
    windows[:,:,1:] -= missed[:,:,:-30]
    idx = np.arange(y.size),q.reshape(configs,-1)
    expected = (prob[idx]*active.reshape(configs,-1)).sum(1)/n
    oracle = (np.arange(66)+12*np.maximum(y[:,:,None]-np.arange(66),0)).min(2)
    regret = (q+12*np.maximum(0,y-q)-oracle)/np.maximum(1,oracle)
    return dict(cost=(q+12*np.maximum(0,y-q)).mean((1,2)),regret=regret.mean((1,2)),failed=(windows>1).sum((1,2)),expected=expected,
                forecast_loss=loss[idx].mean(1),base=low.mean((1,2)),reserve=q.mean((1,2)))


def sweep(folder,case):
    def read(r):
        with np.load(folder/f'{case}_{r}.npz') as f:
            return tuple(f[f'arr_{i}'] for i in range(4)),f['context'],f['y']
    full,ctx,y = read(1.)
    loss,p = full[:2]
    guards = {z:(loss+z*p).argmin(1) for z in PRICES}
    for ratio in (.5,1.,0.):
        values = read(ratio)[0]
        penalty,addon = pricing(values,ctx)
        obj = objectives(values)
        for alpha in (0.,.25,.5,.75,1.):
            bases = {w:(mix(obj,alpha)+w*penalty).argmin(1) for w in WEIGHTS}
            for buf in (0,1):
                specs = [(w,z) for w in WEIGHTS for z in PRICES]
                low = np.stack([bases[w] for w,_ in specs]).astype(np.int16)
                high = np.maximum(low,np.minimum(65,np.stack([guards[z] for _,z in specs])+buf*addon))
                stats = trace(y,low,high,p,loss)
                for i,(w,z) in enumerate(specs):
                    yield dict(case=case,ratio=ratio,alpha=alpha,weight=w,price=z,buffer=buf,
                               **{k:v[i] for k,v in stats.items()})


def main(folder,out):
    rows = []
    for case in CASES:
        rows.extend(sweep(folder,case))
        print(case,flush=True)
    write(out,'search',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
