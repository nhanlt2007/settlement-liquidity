"""Reconstruct metrics, including operational and conformal coverage separately."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import counts,write
from v13.data import ROOT,CASES as SETTINGS
from v22.validate import FIELDS,TEST

CASES = tuple(SETTINGS)
METHODS = ('MSE','MSE_INFO','V20','V21','ECON','TAIL','CONTROL','V22','SAFE','LEAN','OPEN')


def cohort(out):
    from v22 import guard
    meta = json.loads((out/'manifest.json').read_text())
    name = meta['primary']
    assert name in ('V22','V22G')
    seeds,methods = (TEST,METHODS) if name=='V22' else (guard.TEST,guard.METHODS)
    assert meta['seeds']==list(seeds)
    return seeds,methods,name


def read(out):
    meta = json.loads((out/'manifest.json').read_text())
    seeds,methods,name = cohort(out)
    assert meta['cases']=={k:list(v) for k,v in SETTINGS.items()} and meta['source']=='synthetic'
    for path,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    targets = np.empty((8,len(seeds),240))
    q = np.empty((len(methods),*targets.shape),np.int16)
    base,n = np.empty_like(q),np.empty_like(q)
    point = np.empty_like(q,dtype=float)
    upper = np.empty((2,*targets.shape))
    for j,case in enumerate(CASES):
        with gzip.open(out/case/'daily.csv.gz','rt') as f:
            reader = csv.reader(f)
            assert next(reader)==FIELDS
            for i,seed in enumerate(seeds):
                for k,method in enumerate(methods):
                    last = -30
                    for t in range(240):
                        s,m,day,y,b,a,h,p,u = next(reader)
                        assert (s,m,day)==(str(seed),method,str(t))
                        y,p = float(y),float(p)
                        assert 0<=y<np.inf and np.isfinite(p)
                        if k==0:
                            targets[j,i,t] = y
                        assert y==targets[j,i,t]
                        b,a,h = int(b),int(a),int(h)
                        assert h==max(0,last+30-t) and 0<=b<=a<=65
                        if k<2:
                            upper[k,j,i,t] = float(u)
                            assert p<=float(u)<np.inf and b==a and a>=min(65,float(u))
                        else:
                            assert u=='' and (h or b==a)
                        base[k,j,i,t],q[k,j,i,t],n[k,j,i,t],point[k,j,i,t] = b,a,h,p
                        if a<y:
                            last = t
            assert next(reader,None) is None
    for a,b in [('standard','outage'),('merchant','joint')]:
        i,j = CASES.index(a),CASES.index(b)
        for v in (targets,q[0],point[0],upper[0]):
            np.testing.assert_array_equal(v[i],v[j])
    if name=='V22':
        assert (point[[2,3,4,6]]==point[2]).all()
        assert (point[[5,7,8,9,10]]==point[5]).all()
    return targets,q,base,n,point,upper


def outcomes(y,q):
    oracle = np.minimum.reduce([v+12*np.maximum(y-v,0) for v in range(66)])
    cost = q+12*np.maximum(y-q,0)
    return cost,(cost-oracle)/np.maximum(1,oracle)


def prediction(error):
    mse = np.mean(error**2)
    return dict(mae=np.abs(error).mean(),mse=mse,rmse=np.sqrt(mse),bias=error.mean())


def rolling(indicator):
    return np.lib.stride_tricks.sliding_window_view(indicator,30,axis=-1).sum(-1)


def main(out):
    seeds,methods,primary = cohort(out)
    y,q,base,n,point,upper = read(out)
    cost,regret = outcomes(y,q)
    error = point-y
    misses = y>q
    windows = rolling(misses)
    coverage = rolling(y<=upper)
    assert windows.shape==(len(methods),8,len(seeds),211)
    for file,series,flags in [('windows',windows,misses),('covered_days',coverage,y<=upper)]:
        with gzip.open(out/(file+'.csv.gz'),'wt',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(['method','case','seed',*['start_'+str(i) for i in range(211)]])
            for k,method in enumerate(methods[:len(series)]):
                for j,case in enumerate(CASES):
                    for i,seed in enumerate(seeds):
                        np.testing.assert_array_equal(series[k,j,i],counts(flags[k,j,i]))
                        w.writerow([method,case,seed,*series[k,j,i]])
    draws = np.random.default_rng(221234).integers(0,len(seeds),(10000,len(seeds)))
    rows,paired = [],[]
    for k,method in enumerate(methods):
        for j,case in enumerate((*CASES,'pooled')):
            s = slice(None) if case=='pooled' else slice(j,j+1)
            w = windows[k,s]
            r = regret[k,s]
            miss = misses[k,s]
            repeat = (n[k,s]>0)&miss
            assert np.array_equal((w>=2).any(-1),repeat.any(-1))
            row = dict(method=method,case=case,windows=w.size,failed=int((w>=2).sum()),
                       failed_paths=int((w>=2).any(axis=(0,2)).sum()),window_violation=(w>=2).mean(),
                       worst_rate=w.max()/30,misses=int(miss.sum()),daily_violation=miss.mean(),
                       reserve_coverage=1-miss.mean(),aci_coverage=(y[s]<=upper[k,s]).mean() if k<2 else '',
                       aci_min_window=coverage[k,s].min()/30 if k<2 else '',
                       infeasible_bounds=int((upper[k,s]>65).sum()) if k<2 else '',
                       protected=int((n[k,s]>0).sum()) if k>=2 else '',repeats=int(repeat.sum()),
                       penalty=(cost[k,s]-q[k,s]).mean(),p95_regret=np.quantile(r,.95),
                       tail5_regret=np.sort(r.ravel())[-int(np.ceil(.05*r.size)):].mean(),
                       base=base[k,s].mean(),extra=(q[k,s]-base[k,s]).mean(),**prediction(error[k,s]))
            for label,vals in [('regret',regret),('cost',cost),('mae',np.abs(error)),('daily_violation',misses)]:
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
