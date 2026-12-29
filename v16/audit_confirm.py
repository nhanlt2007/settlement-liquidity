"""Independent V16G accounting and paired intervals, using only the compact daily log."""
import csv
from datetime import date,timedelta
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import counts,write
from v16.audit import CASES

SEEDS = range(162001,162121)
METHODS = ('MSE','V15','V16','V16G')
ROOT = Path(__file__).resolve().parents[1]


def read(out):
    meta = json.loads((out/'manifest.json').read_text())
    assert meta['primary']=='V16G' and meta['seeds']==list(SEEDS)
    assert list(meta['cases'])==list(CASES) and meta['source']=='synthetic'
    for path,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    days = [str(date(2024,1,1)+timedelta(days=480+i)) for i in range(240)]
    targets = np.empty((8,120,240))
    actions = np.empty((4,8,120,240),int)
    base = np.empty_like(actions)
    with gzip.open(out/'daily.csv.gz','rt') as f:
        reader = csv.reader(f)
        assert next(reader)=='case seed day method y remaining q0 q1 q10 q20 reserve'.split()
        for i,seed in enumerate(SEEDS):
            for j,case in enumerate(CASES):
                for k,method in enumerate(METHODS):
                    last = -30
                    for t,day in enumerate(days):
                        c,s,d,m,y,n,*values = next(reader)
                        assert (c,s,d,m)==(case,str(seed),day,method)
                        y = float(y)
                        assert 0<=y<np.inf
                        if k==0:
                            targets[j,i,t] = y
                        assert y==targets[j,i,t]
                        q0,q1,q10,q20,q = map(int,values)
                        state = max(0,last+30-t)
                        assert state==int(n)
                        assert 0<=q0<=min(q1,q10,q20)<=max(q1,q10,q20)<=65
                        assert q==(q0 if state==0 else q1 if state<10 else q10 if state<20 else q20)
                        if k==0:
                            assert q==q0==q1==q10==q20
                        if k==1:
                            assert q1==q10==q20
                        actions[k,j,i,t],base[k,j,i,t] = q,q0
                        if q<y:
                            last = t
        assert next(reader,None) is None
    np.testing.assert_array_equal(base[2],base[3])
    for a,b in [('standard','outage'),('merchant','joint')]:
        i,j = CASES.index(a),CASES.index(b)
        np.testing.assert_array_equal(targets[i],targets[j])
        np.testing.assert_array_equal(actions[0,i],actions[0,j])
    return targets,actions,base


def main(out):
    y,q,base = read(out)
    opt = np.minimum.reduce([v+12*np.maximum(y-v,0) for v in range(66)])
    cost = q+12*np.maximum(y-q,0)
    regret = (cost-opt)/np.maximum(1,opt)
    misses = y>q
    windows = np.lib.stride_tricks.sliding_window_view(misses,30,axis=-1).sum(-1)
    assert windows.shape==(4,8,120,211)
    with gzip.open(out/'windows.csv.gz','wt',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['method','case','seed',*['start_'+str(i) for i in range(211)]])
        for k,method in enumerate(METHODS):
            for j,case in enumerate(CASES):
                for i,seed in enumerate(SEEDS):
                    np.testing.assert_array_equal(windows[k,j,i],counts(misses[k,j,i]))
                    w.writerow([method,case,seed,*windows[k,j,i]])
    draws = np.random.default_rng(162234).integers(0,120,(10000,120))
    rows,paired = [],[]
    for k,method in enumerate(METHODS):
        for j,case in enumerate((*CASES,'pooled')):
            s = slice(None) if case=='pooled' else slice(j,j+1)
            w = windows[k,s]
            row = dict(method=method,case=case,windows=w.size,failed=int((w>=2).sum()),
                       worst_rate=w.max()/30,misses=int(misses[k,s].sum()),
                       base=base[k,s].mean(),extra=(q[k,s]-base[k,s]).mean())
            for label,vals in [('regret',regret),('cost',cost)]:
                v = vals[k,s].mean(axis=(0,2))
                row[label] = v.mean()
                row[label+'_delta'] = v.mean()-vals[0,s].mean() if k else 0.
                row[label+'_change'] = v.mean()/vals[0,s].mean()-1 if k else 0.
                if method=='V16G':
                    for i,ref in enumerate(METHODS[:-1]):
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
