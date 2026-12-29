"""Historical development paths only, recreated using V13 data generation."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import numpy as np
from v13.data import CASES,scenario,source
from v16.model import DEV,forecast,inputs


def compute(job):
    folder,case = job
    pars,targets,context = [],[],[]
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as data:
            d,y = scenario(data,seed,case)
        par,ctx = forecast(d)
        pars.append(par)
        context.append(ctx)
        targets.append(y[-240:])
    loss,p,mean,_ = inputs(np.vstack(pars))
    np.savez(folder/f'{case}.npz',loss=loss,p=p,mean=mean,y=np.stack(targets),ctx=np.vstack(context))
    return case


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for s in DEV:
        dest = folder/f'dev{s}.npz'
        if not dest.exists():
            np.savez(dest,**source(s)[3])
    with ProcessPoolExecutor(3) as pool:
        for case in pool.map(compute,[(folder,c) for c in CASES]):
            print(case,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
