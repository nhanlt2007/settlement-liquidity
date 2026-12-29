"""Retrospective floors with frozen V23 base actions. Never used to select a model."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES,scenario
from v21.model import BASE,GUARD
from v23.model import options,controllers
from v23.forecast import inputs
from v23.validate import TEST
from v23.audit import outcomes,rolling


def paths(job):
    folder,seed = job
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    table = controllers()[0]
    sample = []
    for c in CASES:
        d,y = scenario(data,seed,c)
        group,opt,_ = options(*inputs(d))
        base = opt[np.arange(240),table[np.arange(240),group,0]]
        sample.append((y[-240:],group,base,opt[:,len(BASE):]))
    return [np.stack(v) for v in zip(*sample)]


def floors(y,g,base,guards):
    # If repeats are forbidden, every permissible guard covers y. Therefore
    # all such policies must visit exactly the same protection states.
    n = np.zeros_like(base)
    for t in range(1,y.shape[-1]):
        n[...,t] = np.where((n[...,t-1]==0)&(base[...,t-1]<y[...,t-1]),
                            29,np.maximum(0,n[...,t-1]-1))
    protected = n>0
    cell = 3*g+np.maximum(0,n-1)//10
    assert (guards[...,0]>=y)[protected].all()
    assert (guards[...,-1]>=base).all() and (np.diff(guards,axis=-1)<=0).all()
    last = (guards>=y[...,None]).sum(-1)-1
    caps = np.full(72,len(GUARD)-1)
    np.minimum.at(caps,cell[protected],last[protected])
    for label,index in [('cell',caps[cell]),('day',last)]:
        q = np.take_along_axis(guards,np.maximum(index,0)[...,None],axis=-1)[...,0]
        q = np.where(protected,q,base)
        assert rolling(y>q).max()<=1
        yield label,q
    yield 'integer',np.where(protected,np.maximum(base,np.ceil(y)),base)


def main(folder,out):
    with ProcessPoolExecutor(3) as pool:
        y,g,base,guards = [np.stack(v,axis=1) for v in zip(*pool.map(paths,[(folder,s) for s in TEST]))]
    with (out/'summary.csv').open() as f:
        ref = {(r['method'],r['case']):r for r in csv.DictReader(f)}
    rows = []
    for label,q in [('base_only',base),*floors(y,g,base,guards)]:
        C,R = outcomes(y,q)
        failures = rolling(y>q)>1
        for i,c in enumerate((*CASES,'pooled')):
            s = slice(None) if c=='pooled' else i
            assert np.isclose(base[s].mean(),float(ref['V23',c]['base']))
            mse = ref['MSE',c]
            rows.append(dict(scenario=c,floor=label,failed=int(failures[s].sum()),
                             cost=C[s].mean(),regret=R[s].mean(),extra=(q-base)[s].mean(),
                             cost_change=C[s].mean()/float(mse['cost'])-1,
                             regret_change=R[s].mean()/float(mse['regret'])-1))
    write(out,'diagnostic',rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
