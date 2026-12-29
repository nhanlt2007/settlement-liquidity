"""Score economic trade-offs only after screening rolling safety on development."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import numpy as np
from v17.search import CASES,DEV,KEYS


def candidates(out):
    ref = json.loads((out/'development.json').read_text())['reference']
    groups = defaultdict(dict)
    for name in ('search','refine','floor','protect'):
        with (out/(name+'.csv')).open() as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            r.setdefault('late',1e-5)
            r.setdefault('cap',0)
            r.setdefault('ceiling',0)
            key = tuple(float(r[k]) for k in KEYS)
            assert r['case'] not in groups[key]
            groups[key][r['case']] = r
    for key,group in groups.items():
        def col(k):
            return np.array([float(group[c][k]) for c in CASES])
        def delta(k):
            return col(k)-np.array([ref[c][k] for c in CASES])
        dc,dr = delta('cost'),delta('regret')
        worst = np.maximum(dc,23*dr)
        yield dict(zip(KEYS,key),repeats=int(col('repeats').sum()),over=int(col('overspend').sum()),
                   risk=float(col('risk').max()),passed=int(((dc<0)&(dr<0)&(col('repeats')==0)).sum()),
                   score=float(worst.max()+.7*worst.mean()+.3*dc.mean()),dc=dc.tolist(),dr=dr.tolist())


def choose(out):
    rows = list(candidates(out))
    assert len(rows)==15552
    valid = [r for r in rows if not r['over'] and not r['repeats'] and r['cal']==1.]
    def best(options):
        return min(options,key=lambda r:(-r['passed'],r['score'],r['risk']))
    main = best(valid)
    models = dict(V17=main,STRICT=best([r for r in valid if r['budget']<=.0006]),
                  RELAX=best([r for r in rows if r['cal']==1 and r['repeats']<=4 and not r['over']]),
                  ECON=min(rows,key=lambda r:r['score']))
    models['RAW'] = dict({k:main[k] for k in KEYS},cal=0.)
    models['NO_CAP'] = dict({k:main[k] for k in KEYS},cap=0.,ceiling=0.)
    meta = json.loads((out/'development.json').read_text())
    meta.update(cases=CASES,development=DEV,grid=len(rows),eligible=len(valid),
                best_count=max(v['passed'] for v in rows),models=models)
    (out/'frozen.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    choose(Path(sys.argv[1]))
