"""Additional precommitted cohort, sharing the ten original evaluation paths."""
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
from v23.validate import FIELDS,TEST,simulate
from v23.direct import decision
from v23.confirmation_inputs import CONFIRM


def append(job):
    folder,seed = job
    results = simulate(job)
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    for case in CASES:
        d,target = scenario(data,seed,case)
        y = target[-240:]
        m,low,q,n,point = decision(d,y)
        results[case].extend((seed,m,t,y[t],low[t],q[t],n[t],point[t],'') for t in range(len(y)))
    return results


def main(folder,out):
    assert not set(TEST).intersection(CONFIRM)
    meta = json.loads((ROOT/'v23/results/test/manifest.json').read_text())
    for path,sha in meta['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
    for name in ('confirmation_inputs.py','direct.py','tune_direct.py','results/direct.json','confirm.py','CONFIRM.md'):
        meta['sha256']['v23/'+name] = hashlib.sha256((ROOT/'v23'/name).read_bytes()).hexdigest()
    meta.update(primary='V23G',seeds=list(CONFIRM),commit=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip() if (ROOT/'.git').exists() else None)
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
        for seed,results in zip(CONFIRM,pool.map(append,[(folder,s) for s in CONFIRM]),strict=True):
            for c,rows in results.items():
                writers[c].writerows(rows)
            print(seed,flush=True)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
