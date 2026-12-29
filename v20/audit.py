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

SEEDS = range(201001,201241)
CASES = tuple(SETTINGS)
METHODS = ('MSE','V19','HYBRID','V20','STRICT','RELAX','POOL','LIMIT','FLAT','ECON')


def read(out,SEEDS,METHODS,primary):
    meta = json.loads((out/'manifest.json').read_text())
    assert meta['primary']==primary and meta['seeds']==list(SEEDS)
    assert list(meta['cases'])==list(CASES) and meta['source']=='synthetic'
    for path,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    targets = np.empty((8,240,240))
    actions = np.empty((len(METHODS),8,240,240),int)
    base = np.empty_like(actions)
    flags = np.zeros((len(METHODS),8,240,240,3),bool)
    events = []
    rules = json.loads((ROOT/'v20/results/frozen.json').read_text())['models']
    if primary=='V20G':
        rules['V20G'] = dict(cuts=[0 if 27<=i<36 else v for i,v in enumerate(rules['V20']['cuts'])])
    # Count and attribute changes on actual protected dates, by regime.
    stats = np.zeros((8,len(METHODS),6,5),int)
    estimated = np.zeros_like(actions,dtype=float)
    for j,case in enumerate(CASES):
        with gzip.open(out/case/'daily.csv.gz','rt') as f:
            reader = csv.reader(f)
            assert next(reader)=='seed method t y base reserve remaining original cell cut risk'.split()
            for i,seed in enumerate(SEEDS):
                for k,method in enumerate(METHODS):
                    last = -30
                    for t in range(240):
                        s,m,day,y,low,q,n,original,cell,cut,risk = next(reader)
                        assert (s,m,day)==(str(seed),method,str(t))
                        y,risk = float(y),float(risk)
                        assert 0<=y<np.inf and 0<=risk<np.inf
                        if k==0:
                            targets[j,i,t] = y
                        assert y==targets[j,i,t]
                        low,q,n,original,cell,cut = map(int,(low,q,n,original,cell,cut))
                        assert n==max(0,last+30-t)
                        assert 0<=low<=q<=original<=65
                        if not n or k==0:
                            assert q==low and risk==0
                        if n and k>=2:
                            assert 0<=cell<108 and risk<=1
                            assert (cell//9)%2==int(n<=5)
                            assert cell%3==int(low>28)+int(low>35)
                            assert cut==(rules[method]['cuts'][cell] if k>2 else 0)
                            assert q==low+int((original-low)*(100-cut)/100+.5)
                            idx = stats[j,k,cell//18]
                            idx[0] += 1
                            idx[1] += original-low
                            idx[2] += original-q
                            idx[3] += int(original>q)
                            idx[4] += int(q<y)
                        else:
                            assert cell==-1 and cut==0 and original==q
                        actions[k,j,i,t],base[k,j,i,t] = q,low
                        estimated[k,j,i,t] = risk
                        repeat = n>0 and y>q
                        flags[k,j,i,t] = (n>0,repeat,original>q)
                        if repeat:
                            events.append(dict(method=method,case=case,seed=seed,t=t,last=last,
                                               y=y,reserve=q,original=original,cell=cell,cut=cut))
                        if q<y:
                            last = t
            assert next(reader,None) is None
    write(out,'events',events)
    write(out,'regimes',[dict(case=c,method=m,regime=g,days=a,original_extra=b,
                              released=v,changed=d,repeats=e)
        for j,c in enumerate(CASES) for k,m in enumerate(METHODS) if k>=2
        for g,(a,b,v,d,e) in enumerate(stats[j,k])])
    for k in range(3,len(METHODS)):
        np.testing.assert_array_equal(base[2],base[k])
    for a,b in [('standard','outage'),('merchant','joint')]:
        i,j = CASES.index(a),CASES.index(b)
        np.testing.assert_array_equal(targets[i],targets[j])
        np.testing.assert_array_equal(actions[0,i],actions[0,j])
    return targets,actions,base,flags,estimated


def main(out):
    primary = json.loads((out/'manifest.json').read_text())['primary']
    confirm = primary=='V20G'
    assert primary in ('V20','V20G')
    seeds = range(202001,202241) if confirm else SEEDS
    methods = ('MSE','V19','HYBRID','V20','V20G') if confirm else METHODS
    y,q,base,flags,estimated = read(out,seeds,methods,primary)
    opt = np.minimum.reduce([v+12*np.maximum(y-v,0) for v in range(66)])
    cost = q+12*np.maximum(y-q,0)
    regret = (cost-opt)/np.maximum(1,opt)
    misses = y>q
    windows = np.lib.stride_tricks.sliding_window_view(misses,30,axis=-1).sum(-1)
    assert windows.shape==(len(methods),8,240,211)
    with gzip.open(out/'windows.csv.gz','wt',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['method','case','seed',*['start_'+str(i) for i in range(211)]])
        for k,method in enumerate(methods):
            for j,case in enumerate(CASES):
                for i,seed in enumerate(seeds):
                    np.testing.assert_array_equal(windows[k,j,i],counts(misses[k,j,i]))
                    w.writerow([method,case,seed,*windows[k,j,i]])
    draws = np.random.default_rng(202234 if confirm else 201234).integers(0,240,(10000,240))
    rows,paired = [],[]
    for k,method in enumerate(methods):
        for j,case in enumerate((*CASES,'pooled')):
            s = slice(None) if case=='pooled' else slice(j,j+1)
            w = windows[k,s]
            row = dict(method=method,case=case,windows=w.size,failed=int((w>=2).sum()),
                       worst_rate=w.max()/30,misses=int(misses[k,s].sum()),
                       protected=int(flags[k,s,...,0].sum()),repeats=int(flags[k,s,...,1].sum()),
                       changed=int(flags[k,s,...,2].sum()),expected=estimated[k,s].sum() if k>=1 else '',
                       penalty=(cost[k,s]-q[k,s]).mean(),
                       p95_regret=np.quantile(regret[k,s],.95),base=base[k,s].mean(),extra=(q[k,s]-base[k,s]).mean())
            for label,vals in [('regret',regret),('cost',cost)]:
                v = vals[k,s].mean(axis=(0,2))
                row[label] = v.mean()
                row[label+'_delta'] = v.mean()-vals[0,s].mean() if k else 0.
                row[label+'_change'] = v.mean()/vals[0,s].mean()-1 if k else 0.
                if method==primary:
                    for i,ref in enumerate(methods):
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
