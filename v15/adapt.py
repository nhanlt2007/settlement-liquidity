"""Test volatility-dependent protection thresholds without exposing scenario IDs."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,scenario
from v14.search import trace
from v15.model import DEV,stress,flexible,base,objectives
from v5.audit import write

GRID = list(product((.7,.8,.9,.95,1.),(130,140,150,160,170,180,190,200),(.0,.55)))
TAILS = list(product((2e-5,4e-5,6e-5,8e-5),(.0001,.00015,.0002,.00025,.0003,.0004,.0005)))


def sweep(folder,case):
    with np.load(folder/f'{case}.npz') as f:
        loss,p,y,mean = f['loss'],f['p'],f['y'],f['mean']
    z = []
    for s in DEV:
        with np.load(folder/f'dev{s}.npz') as data:
            z.append(stress(scenario(data,s,case)[0]))
    z = np.concatenate(z)
    obj = objectives((loss,p,mean,None))
    guards = np.array([flexible(p,z,dict(tail=t,upper=u)) for t,u in TAILS],dtype=np.int16)
    for j in range(0,len(GRID),2):
        low = np.array([base(obj,p,*r) for r in GRID[j:j+2]],dtype=np.int16)
        low = np.repeat(low,len(TAILS),axis=0)
        high = np.maximum(low,np.tile(guards,(2,1)))
        stats = trace(y,low,high,p,loss)
        for i in range(len(low)):
            a,w,slope = GRID[j+i//len(TAILS)]
            t,u = TAILS[i%len(TAILS)]
            yield dict(case=case,alpha=a,price=w,slope=slope,tail=t,upper=u,
                       **{k:v[i] for k,v in stats.items()})


if __name__=='__main__':
    rows = []
    for case in CASES:
        rows.extend(sweep(Path(sys.argv[1]),case))
        print(case,flush=True)
    write(Path(sys.argv[2]),'adaptive',rows)
