"""Paired action differences on the matched 17-level and 66-level policies."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from itertools import islice
import gzip
import csv
import sys
import numpy as np
from v24.audit import cohort,CASES
from v5.audit import write


def compare(job):
    out,c = job
    seeds,methods,_ = cohort(out)
    data = []
    with gzip.open(out/c/'daily.csv.gz','rt') as f:
        reader = csv.reader(f)
        next(reader)
        for seed in seeds:
            selected = {}
            for m in methods:
                rows = list(islice(reader,240))
                if m in ('V24','LADDER'):
                    assert len(rows)==240 and all(r[:2]==[str(seed),m] for r in rows)
                    selected[m] = np.array([r[4:7] for r in rows],int).T
            a,b = selected['V24'],selected['LADDER']
            np.testing.assert_array_equal(a[0],b[0])
            data.append([a[1],b[1],a[2],b[2]])
        assert next(reader,None) is None
    return np.concatenate(data,axis=1)


def main(out):
    with ProcessPoolExecutor(3) as pool:
        data = list(pool.map(compare,[(out,c) for c in CASES]))
    rows = []
    histogram = []
    for case,(a,b,n,m) in zip((*CASES,'pooled'),[*data,np.concatenate(data,axis=1)],strict=True):
        same = (n==m)&(n>0)
        rows.append(dict(case=case,days=a.size,matched_protected=int(same.sum()),
                         different_state=int((n!=m).sum()),lower=int(((a<b)&same).sum()),
                         higher=int(((a>b)&same).sum()),equal=int(((a==b)&same).sum()),
                         delta_total=int((a-b).sum()),delta_matched=int((a-b)[same].sum())))
        for method,q,h in [('V24',a,n),('LADDER',b,m)]:
            x,y = [np.bincount(q[mask],minlength=66) for mask in (h==0,h>0)]
            histogram.extend(dict(case=case,method=method,q=i,free=x[i],protected=y[i]) for i in range(66))
    write(out,'matched',rows)
    write(out,'histogram',histogram)


if __name__=='__main__':
    main(Path(sys.argv[1]))
