"""Compute reusable development-only forecast curves."""
import sys
from pathlib import Path
import numpy as np
from v13.data import DEV,CASES,scenario
from v13.model import context,params,inputs


def main(folder):
    data = []
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as d:
            data.append(dict(d))
    for case in CASES:
        paths = [scenario(d,seed,case) for d,seed in zip(data,DEV,strict=True)]
        y = np.stack([target[-240:] for _,target in paths])
        ctx = np.vstack([context(d)[-240:] for d,_ in paths])
        for ratio in (0.,1.,.5):
            dest = folder/f'{case}_{ratio}.npz'
            print(case,ratio,flush=True)
            curves = inputs(np.vstack([params(d,ratio)[-240:] for d,_ in paths]))
            np.savez(dest,*curves,y=y,context=ctx)


if __name__=='__main__':
    main(Path(sys.argv[1]))
