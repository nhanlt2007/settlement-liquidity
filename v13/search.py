"""Vectorized walk-forward sweep over precomputed forecasts."""
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES
from v13.model import pricing

WEIGHTS = (.25,.35,.45,.5,.55,.6,.65,.7,.75,.8,.9,1.,1.1,1.25,1.4)
PRICES = (200,350,500,700,900,1200,1500,1800,2400,3200,5000,8000)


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
    return dict(regret=regret.mean((1,2)),failed=(windows>1).sum((1,2)),expected=expected,
                forecast_loss=loss[idx].mean(1),base=low.mean((1,2)),reserve=q.mean((1,2)))


def sweep(folder,case,ratio):
    with np.load(folder/f'{case}_{ratio}.npz') as f:
        values = tuple(f[f'arr_{i}'] for i in range(4))
        ctx,y = f['context'],f['y']
    penalty,addon = pricing(values,ctx)
    loss,p = values[:2]
    bases = {w:(loss+w*penalty).argmin(1).astype(np.int16) for w in WEIGHTS}
    guards = {price:(loss+price*p).argmin(1).astype(np.int16) for price in PRICES}
    for buf in (0,1,2):
        specs = [(w,price) for w in WEIGHTS for price in PRICES]
        low = np.stack([bases[w] for w,_ in specs])
        high = np.maximum(low,np.minimum(65,np.stack([guards[z] for _,z in specs])+buf*addon))
        stats = trace(y,low,high,p,loss)
        for i,(w,price) in enumerate(specs):
            yield dict(case=case,weight=w,price=price,buffer=buf,ratio=ratio,
                       **{k:v[i] for k,v in stats.items()})


def main(folder,out):
    rows = []
    for case in CASES:
        for ratio in (0.,.5,1.):
            rows.extend(sweep(folder,case,ratio))
        print(case,flush=True)
    write(out,'search',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
