"""Compute paired development regret for the original benchmark."""
from pathlib import Path
import sys
import numpy as np
from ledger import replay
from checks.replicate import Skip
from v3.paths import initialize,CFG
from v11.benchmark import mse
from v13.data import DEV,CASES,scenario,source
from v5.audit import write


def main(folder):
    initialize()
    records = []
    for seed in DEV:
        print(seed,flush=True)
        days,batches,labels,data = source(seed)
        verified = replay(batches,labels,480,'base',CFG,Skip())[0][True]
        cache = {}
        for case in CASES:
            _,y = scenario(data,seed,case)
            key = y.tobytes()
            if key not in cache:
                cache[key] = mse(days,verified,y)[1]
            q = cache[key]
            z = y[-240:]
            opt = (np.arange(66)+12*np.maximum(z[:,None]-np.arange(66),0)).min(1)
            regret = (q+12*np.maximum(0,z-q)-opt)/np.maximum(1,opt)
            records.append(dict(seed=seed,case=case,cost=(q+12*np.maximum(0,z-q)).mean(),regret=regret.mean()))
    write(folder,'benchmark',records)


if __name__=='__main__':
    main(Path(sys.argv[1]))
