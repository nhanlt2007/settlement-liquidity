"""Reprice every V24 decision independently from the logged state and raw inputs."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from itertools import islice
import csv
import gzip
import sys
import numpy as np
from v13.data import CASES,scenario
from v21.model import GUARD,encode
from v23.forecast import inputs
from v24.model import controllers
from v24.audit import cohort
from v5.audit import write


def reprice(job):
    folder,out,case = job
    seeds,methods,_ = cohort(out)
    name,beta,prices = controllers()[0]
    assert name=='V24'
    # Use one combined scalar loss matrix instead of the two expectation tables.
    grid = np.arange(66)
    nodes = [0]+[i+.5 for i in range(65)]+[66]
    cost = np.array([[q+12*max(0,y-q) for q in range(66)] for y in nodes])
    oracle = cost.min(1,keepdims=True)
    combined = (1-beta)*cost+23*beta*(cost-oracle)/np.maximum(1,oracle)
    guards = 0
    ties = 0
    outside = 0
    distinct = 0
    with gzip.open(out/case/'daily.csv.gz','rt') as f:
        reader = csv.reader(f)
        next(reader)
        for seed in seeds:
            with np.load(folder/f'path{seed}.npz') as raw:
                d,y = scenario(raw,seed,case)
            p,x = inputs(d)
            g = encode(p,x)[0]
            for m in methods:
                chunk = list(islice(reader,240))
                if m=='V24':
                    assert all(r[:2]==[str(seed),m] for r in chunk)
                    base,selected,n = np.array([r[4:7] for r in chunk],int).T
            mass = np.column_stack((1-p[:,0],p[:,:-1]-p[:,1:],p[:,-1]))
            objective = mass@combined+prices[np.arange(240),g,n,None]*p
            assert (objective[np.arange(240),selected]==objective.min(1)).all()
            ties += int(((objective==objective.min(1,keepdims=True)).sum(1)>1).sum())
            protected = n>0
            guards += int(protected.sum())
            levels = np.stack([np.argmax(np.column_stack((p[:,:65]<=a,np.ones(240,bool))),axis=1)
                               for a in GUARD],axis=1)
            same = (levels==selected[:,None]).any(1)
            outside += int((protected&~same).sum())
            distinct += int(((np.diff(levels,axis=1)!=0).sum(1)[protected]+1).sum())
            assert (selected[protected]>=base[protected]).all()
        assert next(reader,None) is None
    return dict(case=case,decisions=len(seeds)*240,priced=len(seeds)*240*66,
                ties=ties,protected=guards,outside_legacy=outside,mean_distinct=distinct/guards)


if __name__=='__main__':
    folder,out = map(Path,sys.argv[1:])
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(reprice,[(folder,out,c) for c in CASES]))
    write(out,'repriced',rows)
