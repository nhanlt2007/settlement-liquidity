"""Precommit a single configuration per risk budget on development paths only."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES
from v15.model import DEV


def select(out):
    def read(name):
        with (out/(name+'.csv')).open() as f:
            yield from csv.DictReader(f)
    refs = list(read('benchmark'))
    assert sorted((int(r['seed']),r['case']) for r in refs)==sorted((s,c) for s in DEV for c in CASES)
    def reference(metric):
        return np.array([np.mean([float(r[metric]) for r in refs if r['case']==c]) for c in CASES])
    cost,regret = reference('cost'),reference('regret')
    keys = ('alpha','price','slope','tail','upper')
    groups = defaultdict(dict)
    for name in ('search','adaptive'):
        for r in read(name):
            r.setdefault('upper',r['tail'])
            key = tuple(float(r[k]) for k in keys)
            assert r['case'] not in groups[key]
            groups[key][r['case']] = r
    assert len(groups)==4760
    candidates = []
    for key,group in groups.items():
        def col(metric):
            return np.array([float(group[c][metric]) for c in CASES])
        if col('failed').max()>0:
            continue
        dc,dr = col('cost')-cost,col('regret')-regret
        worst = np.maximum(dc,23*dr)
        score = worst.max()+.7*worst.mean()+.3*dc.mean()
        candidates.append((float(score),key,float(col('expected').max()),int(((dc<0)&(dr<0)).sum())))
    def best(limit):
        score,key,risk,passed = min(row for row in candidates if row[2]<=limit)
        return dict(zip(keys,key),score=score,risk=risk,limit=limit,passed=passed)
    models = dict(V15=best(.003),TIGHT=best(.0005),FLEX=best(.008),EDGE=best(.02))
    frozen = dict(models=models,development=DEV,cases=CASES,grid=len(groups),
                  safe_candidates=len(candidates),best_count=max(row[3] for row in candidates))
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2)+'\n')


if __name__=='__main__':
    select(Path(sys.argv[1]))
