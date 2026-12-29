"""Deterministic selection on the 390 earlier synthetic paths."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import numpy as np
from v18.search import KEYS,benchmark,CASES,DEV,BASES,GUARDS,REFINE_BASES,REFINE_GUARDS


def candidates(out):
    ref = benchmark()
    groups = defaultdict(dict)
    for name in ('grid.csv','refine.csv'):
        with (out/name).open() as f:
            data = list(csv.DictReader(f))
        for r in data:
            key = tuple(float(r[k]) for k in KEYS)
            assert r['case'] not in groups[key]
            groups[key][r['case']] = r
    assert len(groups)==len(BASES)*len(GUARDS)+len(REFINE_BASES)*len(REFINE_GUARDS)
    for key,g in groups.items():
        def values(k):
            return np.array([float(g[c][k]) for c in CASES])
        dc,dr = (values(k)-np.array([ref[c][k] for c in CASES]) for k in ('cost','regret'))
        d = np.maximum(dc,23*dr)
        repeats = values('repeats')
        yield dict(zip(KEYS,key),passed=int(((d<0)&(repeats==0)).sum()),wins=int((d<0).sum()),
                   repeats=int(repeats.sum()),risk=float(values('risk').sum()),
                   score=float(d.max()+.7*d.mean()+.3*dc.mean()),dc=dc.tolist(),dr=dr.tolist())


def choose(out):
    rows = list(candidates(out))
    safe = [r for r in rows if r['repeats']==0]
    def best(group):
        return min(group,key=lambda r:(-r['passed'],r['score'],r['risk']))
    main = best(r for r in safe if r['risk']<=1)
    models = dict(V18=main,STRICT=best(r for r in safe if r['risk']<=.25),
                  BEST=best(safe),BAL=min((r for r in rows if r['repeats']<=10),key=lambda r:r['score']),
                  ECON=min((r for r in rows if r['wins']==8),key=lambda r:(r['repeats'],r['score'])))
    spec = {k:main[k] for k in KEYS}
    models['FLAT'] = dict(spec,stress=0.,cluster=0.,level=0.,pad=0.,late=1.)
    models['MOMENT'] = spec
    meta = dict(cases=CASES,development=DEV,grid=len(rows),safe=len(safe),reference=benchmark(),
                eligible=sum(r['risk']<=1 for r in safe),models=models)
    (out/'frozen.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    choose(Path(sys.argv[1]))
