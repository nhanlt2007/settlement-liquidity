"""Re-evaluate the fixed controls and V22G on the confirmation cohort."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import csv
import gzip
import hashlib
import json
import subprocess
import sys
import numpy as np
from v13.data import ROOT,CASES,scenario
from v22.guard import TEST,guarded,pooled
from v22.validate import FIELDS,TEST as FIRST
from v22.model import inputs,load,probes,LEVELS
from v22.tail import metrics
from v5.audit import write


def simulate(job):
    folder,seed = job
    with np.load(folder/f'path{seed}.npz') as f:
        data = dict(f)
    scores,results = [],{}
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
        for method,low,q,n,point in guarded(d,y):
            rows.extend((seed,method,t,y[t],low[t],q[t],n[t],point[t],'') for t in range(len(y)))
        results[case] = rows
        p,x = inputs(d)
        q,raw,hit = probes(p,y)
        fixed = np.take_along_axis(pooled(p,x),q,axis=1)
        scores.append([metrics(a,hit) for a in (raw,fixed)])
    return results,scores


def main(folder,out):
    assert not (set(TEST)&(set(FIRST)|set(load()['development'])))
    meta = json.loads((out.parent/'test/manifest.json').read_text())
    assert meta['primary']=='V22' and meta['seeds']==list(FIRST)
    for f in ('guard.py','followup.py','confirm.py','CONFIRM.md'):
        path = 'v22/'+f
        meta['sha256'][path] = hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    meta.update(primary='V22G',seeds=list(TEST),commit=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip() if (ROOT/'.git').exists() else None)
    out.mkdir(parents=True,exist_ok=False)
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    collected = []
    with ExitStack() as stack,ProcessPoolExecutor(4) as pool:
        writers = {}
        for c in CASES:
            path = out/c
            path.mkdir()
            f = stack.enter_context(gzip.open(path/'daily.csv.gz','wt',compresslevel=3,newline=''))
            writers[c] = csv.writer(f,lineterminator='\n')
            writers[c].writerow(FIELDS)
        for seed,(results,scores) in zip(TEST,pool.map(simulate,[(folder,s) for s in TEST]),strict=True):
            for c,rows in results.items():
                writers[c].writerows(rows)
            collected.append(scores)
            print(seed,flush=True)
    aggregate(np.array(collected),out)


def aggregate(data,out):
    assert data.shape==(len(TEST),8,2,4,len(LEVELS))
    np.testing.assert_array_equal(data[:,:,0,1],data[:,:,1,1])
    np.savez_compressed(out/'tail_by_seed.npz',totals=data)
    rows,summary = [],[]
    draws = np.random.default_rng(221234).integers(len(TEST),size=(10000,len(TEST)))
    for i,c in enumerate((*CASES,'pooled')):
        sample = data.sum(1) if c=='pooled' else data[:,i]
        days = 240*(8 if c=='pooled' else 1)
        for j,name in enumerate(('MOMENT','V22G')):
            for tau,(pred,hits,bs,ll) in zip(LEVELS,sample[:,j].sum(0).T,strict=True):
                rows.append(dict(case=c,forecast=name,tau=tau,days=len(TEST)*days,observed=int(hits),
                                 expected=pred,gap=pred-hits,brier=bs/(len(TEST)*days),logloss=ll/(len(TEST)*days)))
        for k,label in [(2,'brier'),(3,'logloss')]:
            stat = sample[:,:,k].mean(-1)/days
            diff = stat[:,1]-stat[:,0]
            lo,hi = np.quantile(diff[draws].mean(1),[.025,.975])
            summary.append(dict(case=c,metric=label,raw=stat[:,0].mean(),calibrated=stat[:,1].mean(),
                                change=stat[:,1].mean()/stat[:,0].mean()-1,delta=diff.mean(),low=lo,high=hi))
    write(out,'tails',rows)
    write(out,'scores',summary)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
