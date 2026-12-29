"""Score frozen V20G separately from V20's original evaluation."""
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
from v20.validate import FIELDS,TEST
from v20.confirm import CONFIRM,guarded
from v20.model import load,predict


def score(job):
    folder,seed = job
    models = guarded(load())
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    result = {}
    for c in CASES:
        d,y = scenario(data,seed,c)
        y = y[-240:]
        mse = data['MSE_'+c][1].astype(int)
        last = -30
        rows = []
        for t,q in enumerate(mse):
            rows.append((seed,'MSE',t,y[t],q,q,max(0,last+30-t),q,-1,0,0.))
            if y[t]>q:
                last = t
        for name,low,q,diag in predict(d,y,models):
            rows.extend((seed,name,i,*v) for i,v in enumerate(zip(y,low,q,*diag,strict=True)))
        result[c] = rows
    return result


def main(folder,out):
    assert set(CONFIRM).isdisjoint([*TEST,*load()['development']])
    meta = json.loads((out.parent/'test/manifest.json').read_text())
    files = [*meta['sha256'],'v20/CONFIRM.md','v20/confirm.py','v20/confirm_eval.py']
    meta.update(primary='V20G',seeds=list(CONFIRM),
                paired_bootstrap=dict(draws=10000,seed=202234,unit='path'),
                sha256={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in files},
                commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip()
                if (ROOT/'.git').exists() else None)
    out.mkdir(parents=True,exist_ok=False)
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with ExitStack() as stack,ProcessPoolExecutor(4) as pool:
        writers = {}
        for c in CASES:
            (out/c).mkdir()
            f = stack.enter_context(gzip.open(out/c/'daily.csv.gz','wt',compresslevel=3,newline=''))
            writers[c] = csv.writer(f,lineterminator='\n')
            writers[c].writerow(FIELDS)
        for seed,results in zip(CONFIRM,pool.map(score,[(folder,s) for s in CONFIRM]),strict=True):
            for c,rows in results.items():
                writers[c].writerows(rows)
            print(seed,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
