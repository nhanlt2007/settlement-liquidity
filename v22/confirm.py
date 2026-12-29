"""Paired synthetic holdout. Only the benchmark is fit in this step."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
import numpy as np
from v14.prepare import replay,Skip,CFG,initialize
from v21.benchmark import mse
from v13.model import features
from v13.data import CASES,source,scenario

TEST = range(222001,222321)


def prepare(job):
    folder,seed = job
    days,batches,labels,data = source(seed)
    verified = replay(batches,labels,480,'base',CFG,Skip())[0][True]
    cache = {}
    for case in CASES:
        d,y = scenario(data,seed,case)
        key = y.tobytes()
        if key not in cache:
            cache[key] = mse(days,verified,y)
        data['MSE_'+case] = cache[key]
        data["MSE_INFO_"+case] = mse(days,verified,y,features(d))
    np.savez(folder/f'path{seed}.npz',**data)
    return seed


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(5,mp_context=get_context('spawn'),initializer=initialize) as pool:
        for s in pool.map(prepare,[(folder,s) for s in TEST]):
            print(s,flush=True)
