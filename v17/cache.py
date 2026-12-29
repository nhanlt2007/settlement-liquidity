"""Rebuild the two historical V16 samples as development data for V17."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import source,scenario,CASES
from v16.model import forecast,regime,inputs

DEV = [*range(161001,161121),*range(162001,162121)]


def build(job):
    folder,seed = job
    path = folder/f'dev{seed}.npz'
    if not path.exists():
        np.savez(path,**source(seed)[3])
    return seed


def compute(job):
    folder,case = job
    pars,targets,context = [],[],[]
    for s in DEV:
        with np.load(folder/f'dev{s}.npz') as data:
            d,y = scenario(data,s,case)
        par,ctx = forecast(d)
        pars.append(par)
        targets.append(y[-240:])
        context.append(np.column_stack((ctx,regime(d)[2][-240:])))
    loss,p,mean,_ = inputs(np.vstack(pars))
    np.savez(folder/f'{case}.npz',loss=loss,p=p,mean=mean,y=np.stack(targets),ctx=np.vstack(context))
    return case


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        for s in pool.map(build,[(folder,s) for s in DEV]):
            if s%30==0:
                print(s,flush=True)
        for case in pool.map(compute,[(folder,c) for c in CASES]):
            print(case,flush=True)
