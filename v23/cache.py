"""Materialize only the two archived V22 evaluation cohorts for policy design."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,scenario
from v21.cache import build
from v22.validate import TEST as FIT
from v22.guard import TEST as TUNE
from v23.forecast import inputs

DEV = [*FIT,*TUNE]


def compute(job):
    folder,c = job
    paths = []
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as f:
            d,y = scenario(f,seed,c)
        p,x = inputs(d)
        paths.append((p,x,y[-240:]))
    p,x,y = zip(*paths)
    np.savez(folder/f'{c}.npz',p=np.vstack(p),x=np.vstack(x),y=np.stack(y))
    return c


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(build,[(folder,s) for s in DEV]))
        for c in pool.map(compute,[(folder,c) for c in CASES]):
            print(c,flush=True)
