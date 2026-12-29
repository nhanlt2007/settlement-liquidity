"""Retrospective risk floor at MSE cost, holding V24 free actions fixed."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,scenario
from v5.audit import write
from v21.model import encode
from v23.forecast import inputs
from v23.model import expected
from v24.cohort import TEST
from v24.model import controllers,stage,play
from v24.audit import outcomes,rolling


def paths(job):
    folder,seed = job
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    name,beta,table = controllers()[0]
    assert name=='V24'
    for_case = []
    for c in CASES:
        d,target = scenario(data,seed,c)
        y = target[-240:]
        p,x = inputs(d)
        g,_,_ = encode(p,x)
        low,q,n = play(p,stage(expected(p),beta),g,y,table)
        guard = np.zeros(240,bool)
        left = 0
        for t in range(240):
            guard[t] = left>0
            left = 29 if not left and low[t]<y[t] else max(0,left-1)
        minimum = np.where(guard,np.maximum(low,np.ceil(y)),low)
        assert minimum.max()<=65 and rolling(y>minimum).max()<=1
        mse = outcomes(y,data['MSE_'+c][1])[0].sum()
        fixed = low.sum()+12*np.maximum(0,y-low)[~guard].sum()
        observed = p[np.arange(240),q][n>0].sum()
        for_case.append((p[guard],low[guard],minimum[guard],mse,fixed,observed,
                         (q-low).sum(),int((n>0).sum()),outcomes(y,q)[0].sum()))
    return for_case


def dual(p,low,minimum,budget):
    """Lower bound on sum of modeled repeat probabilities, not realized misses."""
    if budget<(minimum-low).sum():
        raise ValueError('Even hindsight cannot meet the cost budget')
    q = np.arange(66)
    extra = q-low[:,None]
    legal = q>=minimum[:,None]
    start,end = 0.,2.
    best,weight = 0.,0.
    for _ in range(40):
        multiplier = (start+end)/2
        v = np.where(legal,p+multiplier*extra,np.inf)
        k = v.argmin(1)
        lower = v[np.arange(len(k)),k].sum()-multiplier*budget
        if lower>best:
            best,weight = lower,multiplier
        if (k-low).sum()>budget:
            start = multiplier
        else:
            end = multiplier
    return best,weight


def main(folder,out):
    with ProcessPoolExecutor(3) as pool:
        paths_by_seed = list(pool.map(paths,[(folder,s) for s in TEST]))
    rows = []
    for case,records in zip(CASES,zip(*paths_by_seed),strict=True):
        arrays = list(zip(*records))
        p,low,minimum = map(np.concatenate,arrays[:3])
        mse,fixed,observed,extra,protected,total = map(sum,arrays[3:])
        budget = mse-fixed
        risk,lam = dual(p,low,minimum,budget)
        days = len(TEST)*240
        rows.append(dict(case=case,days=days,protected=protected,no_repeat_protected=len(low),
                         mse=mse/days,v24=total/days,fixed=fixed/days,extra=extra/days,
                         budget_per_day=budget/days,minimum_extra=(minimum-low).sum()/days,
                         actual_risk=observed,lower_risk=risk,multiplier=lam))
    write(out,'bound',rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
