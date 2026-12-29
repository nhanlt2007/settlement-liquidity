"""Run the frozen V25 policies on the independent sample."""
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
from v25.model import load,predict
from v25.signals import context

from v25.cohort import TEST
FIELDS = 'seed method t y base reserve remaining point upper'.split()


def simulate(job):
    folder,seed = job
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    results = {}
    for case in CASES:
        d,target = scenario(data,seed,case)
        y = target[-240:]
        rows = []
        for method in ('MSE','MSE_INFO'):
            point,q,upper = data[method+'_'+case]
            last = -30
            for t in range(len(y)):
                assert int(q[t])==q[t]
                rows.append((seed,method,t,y[t],int(q[t]),int(q[t]),max(0,last+30-t),point[t],upper[t]))
                if y[t]>q[t]:
                    last = t
        for method,low,q,n,point in predict(d,y,context(d,seed)):
            rows.extend((seed,method,t,y[t],low[t],q[t],n[t],point[t],'') for t in range(len(y)))
        results[case] = rows
    return results


def main(folder,out):
    frozen = load()
    assert not set(TEST).intersection(frozen['development'])
    assert frozen['cases']=={c:list(r) for c,r in CASES.items()}
    meta = json.loads((ROOT/'v24/results/test/manifest.json').read_text())
    for path,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    paths = list(meta['sha256'])+['v25/'+s for s in ('PROTOCOL.md','cache.py','model.py','search.py',
        'cohort.py','signals.py','forecast.py','prepare.py','tail.py','trace.py','evidence.py','validate.py','results/frozen.json')]
    meta['paired_bootstrap'] = dict(draws=10000,seed=251234,unit='path')
    meta.update(primary='V25',seeds=list(TEST),sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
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
