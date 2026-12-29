"""Estimate a power correction to the predictive tail using archived paths."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES
from v21.search import fit as stats_for_case
from v22.cache import FIT
from v22.model import GROUP,LEVELS,PIVOT,probes,adjust,risk_group


def calibration(job):
    folder,c = job
    n = len(FIT)*240
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = f['p'][:n],f['x'][:n],f['y'][:len(FIT)]
    _,prob,hit = probes(p,y)
    labels = risk_group(x)
    return np.array([[a[labels==i].sum(0) for a in (prob,hit)] for i in range(len(GROUP))])


def estimate(counts):
    rows,slopes = [],[]
    for group,(expected,seen) in zip(GROUP,counts,strict=True):
        # Partial pooling toward identity, downweight rare levels, extrapolate
        # only a bounded log slope. Duplicate scenario days are not independent.
        z = np.log(PIVOT/np.array(LEVELS))
        w = np.minimum(expected,1500)
        target = np.log((seen+25)/(expected+25))
        slope = float(np.clip((w*z)@target/(2000+w@(z*z)),-.06,.18))
        slopes.append(slope)
        for i,tau in enumerate(LEVELS):
            rows.append(dict(group=group,tau=tau,expected=expected[i],observed=int(seen[i]),slope=slope))
    return slopes,rows


def transform(job):
    folder,c,slopes = job
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = f['p'],f['x'],f['y']
    p = adjust(p,x,slopes)
    sub = folder/'adjusted'
    n = len(FIT)*240
    np.savez(sub/f'{c}.npz',p=p[:n],x=x[:n],y=y[:len(FIT)])
    result = stats_for_case((sub,c))
    from v21.model import encode
    g,q,_ = encode(p,x)
    np.savez(folder/f'plan_{c}.npz',group=g,q=q,y=y,p=p)
    return result


def main(folder,out):
    (folder/'adjusted').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        counts = sum(pool.map(calibration,[(folder,c) for c in CASES]))
        slopes,rows = estimate(counts)
        write(out,'calibration',rows)
        print(dict(zip(GROUP,slopes)),flush=True)
        chunks = list(pool.map(transform,[(folder,c,slopes) for c in CASES]))
    trans,sums,count = (sum(items) for items in zip(*chunks))
    assert count.min()>0 and trans.sum()==len(FIT)*239*len(CASES)
    stats = dict(transition=(trans/trans.sum(1,keepdims=True)).tolist(),
                 **dict(zip(('cost','regret','prob'),(sums/count[:,None]).tolist())))
    (folder/'fit.json').write_text(json.dumps(dict(slopes=slopes,stats=stats),allow_nan=False))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
