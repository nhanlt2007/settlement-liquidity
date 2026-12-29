"""Replay the selected tables chronologically, including all guard restarts."""
from pathlib import Path
import json
import sys
import numpy as np
from v5.audit import write
from v20.model import plans,apply,replay
from v20.cache import CASES
from v20.search import benchmark


def verify(folder,out):
    frozen = json.loads((out/'frozen.json').read_text())
    stats = {k:0. for k in frozen['models']}
    ref = benchmark()
    rows = []
    for j,c in enumerate(CASES):
        with np.load(folder/f'{c}.npz') as f:
            p,x,y = (f[k] for k in ('p','x','y'))
        plan = plans(p,x)
        oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
        for name,r in frozen['models'].items():
            low,normal,late = apply(plan,r)
            paths = [replay(*args) for args in zip(y,low.reshape(y.shape),normal.reshape(y.shape),
                                                   late.reshape(y.shape),strict=True)]
            q,state = (np.stack(z) for z in zip(*paths,strict=True))
            cost = q+12*np.maximum(y-q,0)
            repeats = int(((y>q)&(state>0)).sum())
            risk = p[np.arange(len(p)),q.ravel()][state.ravel()>0].sum()
            stats[name] += risk
            dc = cost.mean()-ref[c]['cost']
            dr = ((cost-oracle)/np.maximum(1,oracle)).mean()-ref[c]['regret']
            if 'dc' in r:
                assert repeats==0
                np.testing.assert_allclose([dc,dr],[r['dc'][j],r['dr'][j]],rtol=0,atol=1e-10)
            rows.append(dict(case=c,method=name,dc=dc,dr=dr,repeats=repeats,risk=risk))
        print(c,'OK',flush=True)
    for name,actual in stats.items():
        r = frozen['models'][name]
        if 'dc' in r:
            np.testing.assert_allclose(actual,frozen['baseline_risk']+r['added_risk'],rtol=0,atol=1e-9)
    write(out,'replay',rows)


if __name__=='__main__':
    verify(Path(sys.argv[1]),Path(sys.argv[2]))
