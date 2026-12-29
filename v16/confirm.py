"""Precommitted second sample. Keep first holdout results separate."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import csv
import gzip
import hashlib
import json
import subprocess
import sys
import numpy as np

from ledger import replay
from checks.replicate import Skip
from v3.paths import initialize,CFG
from v11.benchmark import mse
from v11.validate import fixed,records
from v13.data import CASES,ROOT,source,scenario
from v15.model import curves,base,guard,table,load as previous
from v16.model import load,forecast,inputs,plan,regime,objectives

SEEDS = range(162001,162121)


def guarded(values,ctx,group,spec):
    actions,mean = plan(values,ctx,spec)
    # Clustered cancellation increases tail dependence. Use at least the
    # V15 probability floor on those days, keeping the V16 forecast and base.
    floor = guard(values[1],8e-5)
    mask = group>=.5
    actions[mask,1:] = np.maximum(actions[mask,1:],floor[mask,None])
    return actions,mean


def policies(d):
    frozen = load()['models']
    r = previous()['models']['V15']
    old = curves(d)
    low = base(objectives(old),old[1],r['alpha'],r['price'],r['slope'])
    pars,ctx = forecast(d)
    values = inputs(pars)
    group = regime(d)[2][-240:]
    return dict(V15=(table(low,guard(old[1],r['tail'])),old[2]),
                V16=plan(values,ctx,frozen['V16']),
                V16G=guarded(values,ctx,group,frozen['V16']))


def run(seed):
    days,batches,labels,data = source(seed)
    verified = replay(batches,labels,480,'base',CFG,Skip())[0][True]
    cache = {}
    results = []
    for case in CASES:
        d,y = scenario(data,seed,case)
        if y.tobytes() not in cache:
            cache[y.tobytes()] = mse(days,verified,y)
        methods = dict(MSE=fixed(cache[y.tobytes()]),**policies(d))
        for row in records(seed,days,y,methods):
            results.append((case,*(row[k] for k in (
                'seed','day','method','y','remaining','q0','q1','q10','q20','reserve'))))
    return results


def main(out):
    assert set(SEEDS).isdisjoint(load()['development'])
    out.mkdir(parents=True,exist_ok=False)
    manifest = json.loads((ROOT/'v16/results/test/standard/manifest.json').read_text())
    files = [*manifest['sha256'],'v16/confirm.py','v16/CONFIRM.md']
    meta = dict(seeds=list(SEEDS),primary='V16G',source='synthetic',cases=CASES,cfg=CFG,
                commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
                if (ROOT/'.git').exists() else None,
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',compresslevel=3,newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('case seed day method y remaining q0 q1 q10 q20 reserve'.split())
        with ProcessPoolExecutor(4,mp_context=get_context('spawn'),initializer=initialize) as pool:
            for seed,rows in zip(SEEDS,pool.map(run,SEEDS),strict=True):
                w.writerows(rows)
                print(seed,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
