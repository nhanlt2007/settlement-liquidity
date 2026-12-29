"""Compare two protection families using development paths only."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES, DEV
from v13.model import load as previous


def select(out):
    def read(name):
        with (out/(name+'.csv')).open() as f:
            yield from csv.DictReader(f)
    ref = list(read('benchmark'))
    assert [(int(r['seed']),r['case']) for r in ref]==[(s,c) for s in DEV for c in CASES]
    def baseline(k):
        return np.array([float(r[k]) for r in ref]).reshape(-1,len(CASES)).mean(0)
    groups = defaultdict(dict)
    for file in ('search','tail'):
        for row in read(file):
            key = tuple(float(row.get(k,0)) for k in ('ratio','alpha','weight','price','tail','buffer'))
            groups[key][row['case']] = row
    assert len(groups)==8176
    cost,regret = baseline("cost"),baseline("regret")
    candidates = []
    for key, data in groups.items():
        def values(k):
            return np.array([float(data[c][k]) for c in CASES])
        if values('failed').max():
            continue
        dc = values('cost')-cost
        dr = values('regret')-regret
        score = dc[2]+dc.mean()+dc.max()+3*dr.mean()
        candidates.append((float(score),key,float(values('expected').max())))
    def best(limit):
        score,key,risk = min(v for v in candidates if v[2]<=limit)
        return dict(zip(('ratio','alpha','weight','price','tail','buffer'),key),
                    risk=risk,limit=limit,score=score)
    models = dict(V14=best(.008),SAFE=best(.003),LEAN=best(.012))
    for name in ('V13','ECON'):
        spec = previous()['models'][name]
        models[name] = dict(alpha=0.,tail=0.,**{k:spec[k] for k in ('ratio','weight','price','buffer')})
    (out/'frozen.json').write_text(json.dumps(dict(models=models,development=DEV,cases=CASES),
                                             indent=2)+'\n')


if __name__=='__main__':
    select(Path(sys.argv[1]))
