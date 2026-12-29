"""Run the frozen V20 policies on the independent sample."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from v13.data import ROOT,CASES,scenario
from v20.model import load,predict

TEST = range(201001,201241)
FIELDS = 'seed method t y base reserve remaining original cell cut risk'.split()


def simulate(job):
    folder,seed = job
    frozen = load()
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    results = {}
    for case in CASES:
        d,target = scenario(data,seed,case)
        y = target[-240:]
        baseline = data['MSE_'+case][1].astype(int)
        paths = [('MSE',baseline,baseline,None),*predict(d,y,frozen)]
        rows = []
        for method,low,q,diag in paths:
            last = -30
            for t in range(len(y)):
                remaining = max(0,last+30-t)
                if diag is None:
                    original,cell,cut,risk = q[t],-1,0,0.
                else:
                    assert diag[0][t]==remaining
                    original,cell,cut = diag[1][t],diag[2][t],diag[3][t]
                    risk = diag[4][t] if remaining else 0.
                rows.append((seed,method,t,y[t],low[t],q[t],remaining,original,cell,cut,risk))
                if y[t]>q[t]:
                    last = t
        results[case] = rows
    return results


def main(folder,out):
    frozen = load()
    assert not set(TEST).intersection(frozen['development'])
    assert frozen['cases']=={c:list(r) for c,r in CASES.items()}
    meta = json.loads((ROOT/'v19/results/test/manifest.json').read_text())
    paths = list(meta['sha256'])+['v20/'+s for s in ('PROTOCOL.md','cache.py','model.py','search.py',
        'prepare.py','select.py','validate.py','results/frozen.json')]
    meta['paired_bootstrap'] = dict(draws=10000,seed=201234,unit='path')
    meta.update(primary='V20',seeds=list(TEST),sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
                for p in paths},commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip()
                if (ROOT/'.git').exists() else None)
    out.mkdir(parents=True,exist_ok=False)
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with ExitStack() as stack,ProcessPoolExecutor(4) as pool:
        writers = {}
        for c in CASES:
            path = out/c
            path.mkdir()
            f = stack.enter_context(gzip.open(path/'daily.csv.gz','wt',compresslevel=3,newline=''))
            writers[c] = csv.writer(f,lineterminator='\n')
            writers[c].writerow(FIELDS)
        for seed,results in zip(TEST,pool.map(simulate,[(folder,s) for s in TEST]),strict=True):
            for c,rows in results.items():
                writers[c].writerows(rows)
            print(seed,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
