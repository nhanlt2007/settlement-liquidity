"""Retrospective lower bound for the fixed-base, 108-cell reduction family.

Use actual outcomes only here, never for prediction. Before a first repeat,
all zero-repeat candidates share the HYBRID schedule. The largest safe
integer cut per cell minimizes both objectives on that schedule because
protected actions must cover demand. A HYBRID repeat makes that family
infeasible: no smaller top-up can avoid the first repeat.
"""
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v20.model import CELLS,reduce_extra
from v20.cache import CASES


def limits(y,low,q,cell):
    # floor(((100-d)*extra+50)/100) >= ceil(y)-low
    need = np.ceil(y).astype(int)-low
    extra = q-low
    assert np.all(need<=extra)
    active = need>0
    ceiling = np.full(CELLS,100,int)
    max_cut = 100-(100*need[active]-50+extra[active]-1)//extra[active]
    np.minimum.at(ceiling,cell[active],max_cut)
    return ceiling


def main(out):
    with (out/'summary.csv').open() as f:
        stats = {(r['method'],r['case']):r for r in csv.DictReader(f)}
    if int(stats['HYBRID','pooled']['repeats']):
        write(out,'bound',[dict(case=c,feasible=0) for c in CASES])
        return
    ceiling = np.full(CELLS,100,int)
    traces = {}
    for c in CASES:
        with gzip.open(out/c/'daily.csv.gz','rt') as f:
            trace = [(float(r[3]),int(r[4]),int(r[5]),int(r[8]))
                     for r in csv.reader(f) if r[1]=='HYBRID' and int(r[6])>0]
        y,b,q,k = map(np.array,zip(*trace,strict=True))
        assert len(y)==int(stats['HYBRID',c]['protected']) and np.all(k>=0)
        traces[c] = y,b,q,k
        ceiling = np.minimum(ceiling,limits(y,b,q,k))
    rows = []
    for c,(y,b,q,k) in traces.items():
        action = reduce_extra(b,q,ceiling[k])
        assert np.all(action>=y)
        oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
        r = stats['HYBRID',c]
        days = int(r['windows'])//211*240
        rows.append(dict(case=c,feasible=1,cost_gap_lower=float(r['cost_delta'])-(q-action).sum()/days,
                         regret_gap_lower=float(r['regret_delta'])-((q-action)/np.maximum(1,oracle)).sum()/days))
    write(out,'bound',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
