"""Audit threshold compliance independently of the vectorized replay."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES,scenario
from v23.forecast import inputs
from v25.signals import context
from v25.model import load,at,anchor,score,signals_policy
from v25.cohort import TEST


def one(job):
    folder,seed = job
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    conf = load()
    spec = conf['models']['V25']
    reports = []
    for c in CASES:
        d,y = scenario(data,seed,c)
        p,x = inputs(d)
        z = context(d,seed)
        ref,levels,*_ = anchor(p,x)
        base,q,n,law,good,cap = signals_policy(p,z,ref,levels,y[-240:],conf['fit'],spec)
        protected = n>0
        high = q>base
        p0,p1,p2 = (at(law,a) for a in (ref,base,q))
        cut = (base<ref)&~protected
        assert good[cut].all()
        assert (p0[base>ref]>spec['free']).all()
        assert (p1[high]>cap[high]).all()
        assert ((q[high,None]==levels[high]).any(1)).all()
        probs = np.take_along_axis(law,levels,axis=1)
        assert not ((probs<=cap[:,None])&(levels<q[:,None])&high[:,None]).any()
        assert ((p1<=spec['free'])|(base==65)).all()
        flags = protected&(p2>cap)
        assert (q[flags]==levels[flags,-1]).all()
        reports.append([good.sum(),cut.sum(),(ref-base)[cut].sum(),((base>ref)&~protected).sum(),
                        high.sum(),flags.sum(),q.sum(),(y[-240:]>q).sum(),
                        p2[protected].sum(),*z.sum(0),score(z,conf['fit']).sum()])
    return np.array(reports)


def main(folder,out):
    with ProcessPoolExecutor(3) as pool:
        results = np.stack(list(pool.map(one,[(folder,s) for s in TEST])))
    fields = ('qualified reduced_free saved_free raised_free raised_protected cap_unmet '
              'reserve_sum misses protected_expected reliability_sum order_sum outlay_sum score_sum').split()
    rows = []
    for i,c in enumerate((*CASES,'pooled')):
        vals = results[:,i] if i<len(CASES) else results.sum(1)
        totals = vals.sum(0)
        rows.append(dict(case=c,days=len(TEST)*240*(8 if c=='pooled' else 1),
                         **{k:int(v) if j<8 else v for j,(k,v) in enumerate(zip(fields,totals,strict=True))}))
    write(out,'signals',rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
