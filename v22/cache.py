"""Only previous experiments supply development days. No V22 test seeds here."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from v21.cache import DEV as FIT, build, CASES
from v21.validate import TEST as TUNE
from v13.data import scenario
from v19.forecast import inputs
import numpy as np

DEV = [*FIT,*TUNE]


def compute(job):
    folder,c = job
    extra = []
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as f:
            d,y = scenario(f,seed,c)
        p,x = inputs(d)
        extra.append((p,x,y[-240:]))
    p,x,y = zip(*extra)
    np.savez(folder/f'{c}.npz',p=np.vstack(p),x=np.vstack(x),y=np.stack(y))
    return c


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(build,[(folder,s) for s in DEV]))
        for c in pool.map(compute,[(folder,c) for c in CASES]):
            print(c,flush=True)
