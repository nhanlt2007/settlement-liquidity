"""Ex-post diagnostics only. The allocator never receives these labels."""
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v6.report import perfect_guard


def hindsight(y,base):
    """Exact optimum with action >= base, integer q<=65 and no two misses <30 days apart.

    With a full view of outcomes, a shortage can only help if rounding down is
    cheaper than rounding up. Select those savings by weighted interval scheduling.
    """
    y = np.asarray(y,dtype=float)
    base = np.asarray(base,dtype=int)
    assert y.shape==base.shape and (y>=0).all() and (y<=65).all()
    assert (base>=0).all() and (base<=65).all()
    up = np.maximum(np.ceil(y),base)
    down = np.ceil(y)-1
    cost = down+12*(y-down)
    oracle = np.minimum(np.ceil(y),cost)
    denom = np.maximum(1,oracle)
    benefit = np.where(down>=base,(up-cost)/denom,0.)
    value = np.zeros(len(y)+1)
    for i,save in enumerate(benefit):
        value[i+1] = max(value[i],value[max(0,i-29)]+save)
    return float((((up-oracle)/denom).sum()-value[-1])/len(y))


def main(folder):
    groups = defaultdict(lambda:defaultdict(list))
    with gzip.open(folder/'daily.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            groups[row['method']][row['seed']].append(row)
    results = []
    for method in ['V5','V6','V7','STRICT','BALANCED','LEAN','NEAR','COST','PAD','HARD']:
        paths = list(groups[method].values())
        assert len(paths)==20 and all(len(path)==240 for path in paths)
        def bound(path):
            return hindsight([float(r['y']) for r in path],[int(r['q0']) for r in path])
        results.append(dict(method=method,floor_only=np.mean([bound(path) for path in paths]),
                            guard_only=np.mean([perfect_guard(path) for path in paths])))
    write(folder,'hindsight',results)


if __name__=='__main__':
    main(Path(sys.argv[1]))
