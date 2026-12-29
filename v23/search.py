"""Two archived V22 cohorts. No tuning on the V23 holdout."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES,ROOT
from v22.model import constrain,initial_limits
from v22.search import score
from v23.cache import FIT,DEV

GRID = [dict(beta=b,penalty=l,cap=t,late=d) for b in (0,.08,.16,.25,.38,.5)
        for l in (2000,25000,100000) for t in (2e-6,4e-6,6e-6,9e-6,1.3e-5,2e-5,3e-5,5e-5,.00015,.001)
        for d in (0,2)]


def benchmark():
    rows = []
    for folder in ('test','confirm'):
        with (ROOT/f'v22/results/{folder}/summary.csv').open() as f:
            rows.append({r['case']:r for r in csv.DictReader(f) if r['method']=='MSE'})
    return {c:{k:sum(float(r[c][k]) for r in rows)/2 for k in ('cost','regret')} for c in CASES}

def rank(rows):
    ranks = []
    for i,trial in enumerate(zip(*rows,strict=True)):
        worst = [max(r['dc'],r['dr']) for r in trial]
        ranks.append(dict(id=i,**GRID[i],passes=sum(v<0 and not r['repeats'] for v,r in zip(worst,trial)),
                          repeats=sum(r['repeats'] for r in trial),risk=sum(r['risk'] for r in trial),
                          extra=float(np.mean([r['extra'] for r in trial])),worst=max(worst),
                          mean=float(np.mean(worst)),dc=float(np.mean([r['dc'] for r in trial])),
                          dr=float(np.mean([r['dr'] for r in trial]))))
    return ranks


def select(ranks):
    def pick(budget):
        candidates = [r for r in ranks if r['repeats']==0 and r['risk']<=budget]
        return min(candidates,key=lambda r:(-r['passes'],r['worst']+3*r['dc']+.35*r['dr'],r['id']))
    return dict(V23=pick(1.05),SAFE=pick(.45),LEAN=pick(4.))


def main(folder,out):
    fit = json.loads((folder/'fit.json').read_text())
    refs = benchmark()
    history = []
    specs = [dict(s,limits=initial_limits(s).tolist()) for s in GRID]
    with ProcessPoolExecutor(3) as pool:
        for step in range(4):
            np.save(folder/'tables.npy',np.stack([constrain(fit['stats'],s) for s in specs]))
            rows,bounds = zip(*pool.map(score,[(folder,c,refs[c]) for c in CASES]))
            ranks = rank(rows)
            history.extend(dict(step=step,**r) for r in ranks)
            print(step,select(ranks),flush=True)
            if step==0:
                original = min(ranks,key=lambda r:r['worst'])
                write(out,'unconstrained',sum(rows,[]))
            if not any(r['repeats'] for r in ranks) or step==3:
                break
            for s,limit in zip(specs,np.minimum.reduce(bounds),strict=True):
                s['limits'] = np.minimum(s['limits'],np.maximum(0,limit)).tolist()
    write(out,'search',sum(rows,[]))
    write(out,'ranking',history)
    models = {k:specs[v['id']] for k,v in select(ranks).items()}
    models['OPEN'] = GRID[original['id']]
    frozen = dict(**fit,development=DEV,fit_paths=len(FIT),cases=CASES,models=models)
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
