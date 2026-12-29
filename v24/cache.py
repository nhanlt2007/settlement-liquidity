"""Compute day-ahead V23 inputs on retired paths only."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,source,scenario
from v23.forecast import inputs
from v24.cohort import DEV


def one(job):
    folder,seed = job
    path = folder/f'path{seed}.npz'
    if path.exists():
        with np.load(path) as f:
            data = {k:f[k] for k in f if not k.startswith('MSE')}
    else:
        data = source(seed)[3]
    records = []
    for c in CASES:
        d,y = scenario(data,seed,c)
        records.append((*inputs(d),y[-240:]))
    return [np.stack(v) for v in zip(*records)]


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        records = list(pool.map(one,[(folder,s) for s in DEV]))
    for i,c in enumerate(CASES):
        p,x,y = [np.stack([v[i] for v in a]) for a in zip(*records)]
        np.savez(folder/f'{c}.npz',p=p,x=x,y=y)
        print(c,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
