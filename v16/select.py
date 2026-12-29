"""Freeze a common policy across scenarios. Accept only paths without repeat misses."""
from collections import defaultdict
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v16.search import KEYS,BASES,GUARDS,CASES,REFINE_BASES,REFINE_GUARDS
from v16.model import DEV


def candidates(out):
    with (out/'benchmark.csv').open() as f:
        refs = list(csv.DictReader(f))
    def reference(metric):
        return np.array([np.mean([float(r[metric]) for r in refs if r['case']==c]) for c in CASES])
    cost,regret = reference('cost'),reference('regret')
    groups = defaultdict(dict)
    for file in ('screen.csv','refine.csv'):
        with (out/file).open() as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            spec = tuple(float(row[k]) for k in KEYS)
            assert row['case'] not in groups[spec]
            groups[spec][row['case']] = row
    for spec,g in groups.items():
        if set(g)!=set(CASES):
            continue
        def col(k):
            return np.array([float(g[c][k]) for c in CASES])
        dc,dr = col('cost')-cost,col('regret')-regret
        worst = np.maximum(dc,23*dr)
        score = worst.max()+.7*worst.mean()+.3*dc.mean()
        yield dict(zip(KEYS,spec),risk=float(col('expected').max()),score=float(score),
                   passed=int(((dc<0)&(dr<0)).sum()),dc=dc.tolist(),dr=dr.tolist())


def select(out):
    valid = list(candidates(out))
    def best(limit):
        return dict(min((v for v in valid if v['risk']<=limit),key=lambda v:v['score']),limit=limit)
    models = dict(V16=best(.005),CAUTIOUS=best(.002),BALANCED=best(.008),ECON=best(.025))
    flat = dict(models['V16'],decay=0.,stress=0.,pad=0.,tilt=0.)
    models['FLAT'] = {k:flat[k] for k in KEYS}
    frozen = dict(models=models,development=DEV,cases=CASES,grid=len(BASES)*len(GUARDS)+len(REFINE_BASES)*len(REFINE_GUARDS),
                  no_failures=len(valid),best_count=max(v['passed'] for v in valid))
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2)+'\n')


if __name__=='__main__':
    select(Path(sys.argv[1]))
