"""Freeze policies on development paths. No test labels or scenario-specific routing."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import numpy as np
from v13.data import DEV,CASES
from v5.audit import write


def main(out):
    baseline = defaultdict(list)
    with (out/'benchmark.csv').open() as f:
        for r in csv.DictReader(f):
            baseline[r['case']].append(float(r['regret']))
    assert all(len(baseline[c])==len(DEV) for c in CASES)
    groups = defaultdict(dict)
    with (out/'split.csv').open() as f:
        for r in csv.DictReader(f):
            key = tuple(float(r[k]) for k in ('weight','price','buffer','ratio','guard','slope'))
            groups[key][r['case']] = r
    candidates = []
    for (weight,price,buf,ratio,guard,slope),group in groups.items():
        assert set(group)==set(CASES)
        if any(int(r['failed']) for r in group.values()):
            continue
        relative = np.array([float(group[c]['regret'])/np.mean(baseline[c]) for c in CASES])
        candidates.append(dict(weight=weight,price=int(price),buffer=int(buf),ratio=ratio,guard=guard,
            slope=slope,score=relative.max()+.5*relative.mean(),worst=relative.max(),
            expected=max(float(r['expected']) for r in group.values())))
    def best(limit,buffer):
        return min((r for r in candidates if r['expected']<=limit and r['buffer']==buffer and r['guard']==1),
                   key=lambda r:r['score'])
    main = best(.008,1)
    models = dict(V13=main,LEAN=best(.012,1),SAFE=best(.003,1),ECON=best(.02,0),
                  FULL=dict(main,ratio=1.),NO_BUFFER=dict(main,buffer=0))
    for name,r in models.items():
        print(name,r)
        if name in ('FULL','NO_BUFFER'):
            for key in ('score','expected','worst'):
                del r[key]
    write(out,'frontier',[dict(limit=t,**best(t,b)) for t in (.002,.003,.004,.005,.006,.008,.01,.012,.02)
                          for b in (0,1)])
    frozen = dict(models=models,development=DEV,cases=CASES,bookings=12)
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
