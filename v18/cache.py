"""Reconstruct the two V16 cohorts and the V17 cohort as development only."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import source,scenario,CASES
from v17.cache import DEV as EARLIER
from v18.forecast import forecast

DEV = [*EARLIER,*range(171001,171151)]


def build(job):
    folder,seed = job
    path = folder/f'dev{seed}.npz'
    if not path.exists():
        np.savez(path,**source(seed)[3])
    return seed


def compute(job):
    folder,c = job
    ps,ys,xs = [],[],[]
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as f:
            d,y = scenario(f,seed,c)
        p,x = forecast(d)
        ps.append(p)
        ys.append(y[-240:])
        xs.append(x)
    np.savez(folder/f'{c}.npz',p=np.vstack(ps),y=np.stack(ys),x=np.vstack(xs))
    return c


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        for s in pool.map(build,[(folder,s) for s in DEV]):
            if s%30==0:
                print(s,flush=True)
        for c in pool.map(compute,[(folder,c) for c in CASES]):
            print(c,flush=True)
