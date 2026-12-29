"""Reconcile the daily logs, then count rolling windows and paired differences."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import counts,write
from v13.data import ROOT,CASES as SETTINGS

SEEDS = range(171001,171151)
CASES = tuple(SETTINGS)
METHODS = ('MSE','V16','V16G','V17','STRICT','RELAX','ECON','RAW','NO_CAP')


def read(out):
    meta = json.loads((out/'manifest.json').read_text())
    rules = json.loads((ROOT/'v17/results/frozen.json').read_text())['models']
    assert meta['primary']=='V17' and meta['seeds']==list(SEEDS)
    assert list(meta['cases'])==list(CASES) and meta['source']=='synthetic'
    for path,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    targets = np.empty((8,150,240))
    actions = np.empty((9,8,150,240),int)
    base = np.empty_like(actions)
    flags = np.zeros((9,8,150,240,3),bool)
    events = []
    for j,case in enumerate(CASES):
        with gzip.open(out/case/'daily.csv.gz','rt') as f:
            reader = csv.reader(f)
            assert next(reader)=='seed method t y base reserve remaining bank debit risk'.split()
            for i,seed in enumerate(SEEDS):
                for k,method in enumerate(METHODS):
                    last,balance = -30,0
                    for t in range(240):
                        s,m,day,y,low,q,n,bank,debit,risk = next(reader)
                        assert (s,m,day)==(str(seed),method,str(t))
                        y,risk = float(y),float(risk)
                        assert 0<=y<np.inf and 0<=risk<np.inf
                        if k==0:
                            targets[j,i,t] = y
                        assert y==targets[j,i,t]
                        low,q,n,bank,debit = map(int,(low,q,n,bank,debit))
                        assert n==max(0,last+30-t)
                        assert 0<=low<=q<=65
                        if not n or k==0:
                            assert q==low
                        over = False
                        if n and k>=3:
                            r = rules[method]
                            assert bank==balance and 1<=debit<=min(9,bank-n+1)
                            if n<=r['cap']:
                                assert debit==1
                            over = risk>debit*r['budget']/87+1e-12
                            assert not over or q==65
                        else:
                            assert bank==debit==risk==0
                        actions[k,j,i,t],base[k,j,i,t] = q,low
                        repeat = n>0 and y>q
                        flags[k,j,i,t] = (n>0,repeat,over)
                        balance = 87 if y>q else bank-debit if n>1 else 0
                        if repeat or over:
                            events.append(dict(method=method,case=case,seed=seed,t=t,last=last,
                                               y=y,reserve=q,repeat=int(repeat),over=int(over)))
                        if q<y:
                            last = t
            assert next(reader,None) is None
    write(out,'events',events)
    for a,b in [(1,2),(3,7),(3,8)]:
        np.testing.assert_array_equal(base[a],base[b])
    for a,b in [('standard','outage'),('merchant','joint')]:
        i,j = CASES.index(a),CASES.index(b)
        np.testing.assert_array_equal(targets[i],targets[j])
        np.testing.assert_array_equal(actions[0,i],actions[0,j])
    return targets,actions,base,flags


def main(out):
    y,q,base,flags = read(out)
    opt = np.minimum.reduce([v+12*np.maximum(y-v,0) for v in range(66)])
    cost = q+12*np.maximum(y-q,0)
    regret = (cost-opt)/np.maximum(1,opt)
    misses = y>q
    windows = np.lib.stride_tricks.sliding_window_view(misses,30,axis=-1).sum(-1)
    assert windows.shape==(9,8,150,211)
    with gzip.open(out/'windows.csv.gz','wt',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['method','case','seed',*['start_'+str(i) for i in range(211)]])
        for k,method in enumerate(METHODS):
            for j,case in enumerate(CASES):
                for i,seed in enumerate(SEEDS):
                    np.testing.assert_array_equal(windows[k,j,i],counts(misses[k,j,i]))
                    w.writerow([method,case,seed,*windows[k,j,i]])
    draws = np.random.default_rng(171234).integers(0,150,(10000,150))
    rows,paired = [],[]
    for k,method in enumerate(METHODS):
        for j,case in enumerate((*CASES,'pooled')):
            s = slice(None) if case=='pooled' else slice(j,j+1)
            w = windows[k,s]
            row = dict(method=method,case=case,windows=w.size,failed=int((w>=2).sum()),
                       worst_rate=w.max()/30,misses=int(misses[k,s].sum()),
                       protected=int(flags[k,s,...,0].sum()),repeats=int(flags[k,s,...,1].sum()),
                       over=int(flags[k,s,...,2].sum()),penalty=(cost[k,s]-q[k,s]).mean(),
                       p95_regret=np.quantile(regret[k,s],.95),base=base[k,s].mean(),extra=(q[k,s]-base[k,s]).mean())
            for label,vals in [('regret',regret),('cost',cost)]:
                v = vals[k,s].mean(axis=(0,2))
                row[label] = v.mean()
                row[label+'_delta'] = v.mean()-vals[0,s].mean() if k else 0.
                row[label+'_change'] = v.mean()/vals[0,s].mean()-1 if k else 0.
                if method=='V17':
                    for i,ref in enumerate(METHODS):
                        if i==k:
                            continue
                        diff = v-vals[i,s].mean(axis=(0,2))
                        lo,hi = np.quantile(diff[draws].mean(1),[.025,.975])
                        paired.append(dict(case=case,reference=ref,metric=label,difference=diff.mean(),
                                           low=lo,high=hi,wins=int((diff<0).sum()),ties=int((diff==0).sum())))
            row['pass_all'] = int(k>0 and row['failed']==0 and row['cost_delta']<0
                                  and row['regret_delta']<0) if case!='pooled' else ''
            rows.append(row)
    write(out,'summary',rows)
    write(out,'paired',paired)
    print(q.size,'decisions checked,',windows.size,'windows checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
