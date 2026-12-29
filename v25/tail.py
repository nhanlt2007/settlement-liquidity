"""Paired forecasts for identical threshold events, independent of policy actions."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,scenario
from v5.audit import write
from v22.model import probes,LEVELS
from v25.validate import TEST
from v23.forecast import inputs
from v25.model import load
from v25.signals import context
from v25.forecast import adjust


def metrics(prob,hit):
    v = np.clip(prob,1e-15,1-1e-15)
    return np.stack([prob.sum(0),hit.sum(0),((prob-hit)**2).sum(0),
                     -np.where(hit,np.log(v),np.log1p(-v)).sum(0)])


def one(job):
    folder,seed = job
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    result = []
    for c in CASES:
        d,y = scenario(data,seed,c)
        p,x = inputs(d)
        q,raw,hit = probes(p,y[-240:])
        fixed = np.take_along_axis(adjust(p,context(d,seed),load()['fit']),q,axis=1)
        result.append([metrics(a,hit) for a in (raw,fixed)])
    return result


def main(folder,out):
    with ProcessPoolExecutor(4) as pool:
        data = np.array(list(pool.map(one,[(folder,s) for s in TEST])))
    assert data.shape==(len(TEST),8,2,4,len(LEVELS))
    np.testing.assert_array_equal(data[:,:,0,1],data[:,:,1,1])
    np.savez_compressed(out/'tail_by_seed.npz',totals=data)
    rows,summary = [],[]
    draws = np.random.default_rng(251234).integers(len(TEST),size=(10000,len(TEST)))
    for i,c in enumerate((*CASES,'pooled')):
        sample = data.sum(1) if c=='pooled' else data[:,i]
        days = 240*(8 if c=='pooled' else 1)
        for j,name in enumerate(('V24_LEAN','V25')):
            for tau,(pred,hits,bs,ll) in zip(LEVELS,sample[:,j].sum(0).T,strict=True):
                rows.append(dict(case=c,forecast=name,tau=tau,days=len(TEST)*days,observed=int(hits),
                                 expected=pred,gap=pred-hits,brier=bs/(len(TEST)*days),logloss=ll/(len(TEST)*days)))
        for k,label in [(2,'brier'),(3,'logloss')]:
            stat = sample[:,:,k].mean(-1)/days
            diff = stat[:,1]-stat[:,0]
            lo,hi = np.quantile(diff[draws].mean(1),[.025,.975])
            summary.append(dict(case=c,metric=label,raw=stat[:,0].mean(),adjusted=stat[:,1].mean(),
                                change=stat[:,1].mean()/stat[:,0].mean()-1,delta=diff.mean(),low=lo,high=hi))
    write(out,'tails',rows)
    write(out,'scores',summary)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
