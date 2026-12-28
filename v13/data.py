"""Day-ahead interface with a strict cap of twelve, even for missingness."""
from pathlib import Path
import sys
import numpy as np
from v12.data import source as original,scenario as base,ROOT,DEV,SLOTS,CASES as PRIOR

K = 12
CASES = dict(PRIOR,merchant=PRIOR['standard'],outage=PRIOR['standard'],joint=PRIOR['standard'])
LENGTHS = (3,5,7)


def source(seed):
    days,batches,labels,data = original(seed)
    data['merchant'] = np.array([[int(r[2][1:]) for r in day[:SLOTS]] for day in batches])
    return days,batches,labels,data


def blackout(seed,n):
    rng = np.random.default_rng([130832,seed])
    mask = np.zeros(n,bool)
    for start,length in zip((480,560,640),LENGTHS,strict=True):
        t = start+rng.integers(0,81-length)
        mask[t:t+length] = True
    return mask


def scenario(data,seed,case):
    if case not in CASES:
        raise ValueError(case)
    d,y = base(data,seed,case if case in PRIOR else 'standard')
    # The 32 reversal slots are part of the simulator, not a feed to the policy.
    d['gross'] = d['gross'][:,:K].copy()
    if case in ('merchant','joint'):
        rng = np.random.default_rng([130415,seed])
        n = len(y)
        shared = rng.random((n,8))<CASES[case][0]
        revoked = np.take_along_axis(shared,data['merchant'],axis=1)
        # Reproduce the V12 outgoing adjustments exactly, before positive clipping.
        gen = np.random.default_rng([120614,seed])
        gen.random((n,SLOTS))
        revision = gen.normal(size=(n,3))*CASES[case][1]
        out = data['cash'][:,0]+np.rint(revision.sum(1)*1e6).astype(np.int64)
        net = data['cash'][:,1]-(revoked*data['paid']).sum(1)
        y = np.maximum(0,out-net)/1e6
        d['cancel'] = revoked.mean(1)
    if case in ('outage','joint'):
        mask = blackout(seed,len(y))
        d['gross'][mask] = 0
        d['orders'][mask] = 0
    return d,y


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for seed in DEV:
        print(seed,flush=True)
        np.savez(folder/f'dev{seed}.npz',**source(seed)[3])


if __name__=='__main__':
    main(Path(sys.argv[1]))
