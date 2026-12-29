"""Select once on 160 retired paths, with no access to the V25 holdout."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v13.data import ROOT,CASES
from v5.audit import write
from v23.direct import play
from v25.cohort import FIT,TUNE
from v25.forecast import adjust
from v25.model import anchor,at,score,plans,ABLATIONS

GRID = [dict(free=f,guard=h,gate=g,cut=k) for f in (.016,.025,.04)
        for h in (2e-6,4e-6,6e-6,9e-6,1.3e-5,2e-5,5e-5,.00015,.001)
        for g in (.64,.72,.80,.88) for k in (1,2)]


def evaluate(job):
    folder,c = job
    fit = json.loads((folder/'fit.json').read_text())
    with np.load(folder/f'{c}.npz') as f:
        p,x,z,y = [f[k][len(FIT):] for k in ('p','x','z','y')]
    assert len(y)==len(TUNE)
    # Replay the archived MSE from disk to keep the tuning reference disjoint.
    import gzip
    ref = []
    with gzip.open(ROOT/f'v24/results/test/{c}/daily.csv.gz','rt') as f:
        for row in csv.reader(f):
            if row[1]=='MSE' and int(row[0]) in TUNE:
                ref.append((float(row[3]),int(row[5])))
    target,reserve = np.array(ref).T.reshape(2,*y.shape)
    np.testing.assert_array_equal(target,y)
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    def metrics(q):
        cost = q+12*np.maximum(0,y-q)
        return np.array([cost.mean(),((cost-oracle)/np.maximum(1,oracle)).mean()])
    mse = metrics(reserve)
    baseline,levels,*_ = anchor(p,x)
    law = adjust(p,z,fit)
    qual = score(z,fit)
    rows = []
    for i,s in enumerate(GRID):
        base,hi,good,cap = plans(baseline,levels,law,qual,**s)
        q,n = play(y,base,hi)
        repeats = int(((y>q)&(n>0)).sum())
        cost,regret = m = metrics(q)
        dc,dr = m/mse-1
        rows.append(dict(case=c,id=i,cost=cost,regret=regret,dc=dc,dr=dr,repeats=repeats,
                         risk=at(law,q)[n>0].sum(),cuts=int((base<baseline).sum())))
    print(c,flush=True)
    return rows


def main(folder,out):
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(evaluate,[(folder,c) for c in CASES]))
    ranks = []
    for i,trial in enumerate(zip(*rows,strict=True)):
        worst = [max(r['dc'],r['dr']) for r in trial]
        ranks.append(dict(id=i,**GRID[i],passes=sum(w<0 and r['repeats']==0 for w,r in zip(worst,trial)),
                          repeats=sum(r['repeats'] for r in trial),risk=sum(r['risk'] for r in trial),
                          worst=max(worst),dc=np.mean([r['dc'] for r in trial]),
                          dr=np.mean([r['dr'] for r in trial]),cuts=sum(r['cuts'] for r in trial)))
    write(out,'search',sum(rows,[]))
    write(out,'ranking',ranks)
    def pick(budget):
        valid = [r for r in ranks if not r['repeats'] and r['risk']<=budget and r['dr']<0]
        return min(valid,key=lambda r:(-r['passes'],r['worst']+3*r['dc']+.35*r['dr'],r['id']))
    best = pick(.32)
    print(best)
    primary = GRID[best['id']]
    models = dict(V25=primary,**{m:primary for m in ABLATIONS})
    for name,guard in [('STRICT',2e-6),('BALANCED',1.3e-5),('FLEX',5e-5),('OPEN',.001)]:
        models[name] = dict(primary,gate=.64,guard=guard)
    frozen = dict(fit=json.loads((folder/'fit.json').read_text()),development=[*FIT,*TUNE],
                  fit_paths=len(FIT),chosen=best['id'],cases=CASES,models=models)
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
