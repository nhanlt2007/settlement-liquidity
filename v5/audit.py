"""Recompute every action, cost, regret and rolling count from the trace."""
from collections import defaultdict
import csv
from datetime import date, timedelta
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np


def write(out, name, rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w = csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def counts(misses):
    return np.convolve(misses, np.ones(30,dtype=int), 'valid')


def check(rows):
    assert len(rows)==240
    last = -30
    for i,r in enumerate(rows):
        day = date(2024,1,1)+timedelta(days=i+480)
        assert r['day']==str(day) and r['origin']==str(day-timedelta(days=1))
        remaining = max(0,last+30-i)
        assert int(r['remaining'])==remaining
        q = int(r['reserve'])
        plan = [int(r['q'+str(k)]) for k in range(6)]
        assert all(0<=v<=65 for v in plan) and min(plan)==plan[0]
        assert q==plan[(remaining+5)//6] and q-plan[0]==int(r['extra'])
        y = float(r['y'])
        miss = y>q
        if miss:
            last = i
        assert miss==int(r['violated']) and y>=0 and float(r['point'])>=0
        opt = min(a+12*max(0,y-a) for a in range(66))
        cost = q+12*max(0,y-q)
        for k,v in [('cost',cost),('oracle',opt),('regret',(cost-opt)/max(opt,1))]:
            assert abs(v-float(r[k]))<1e-9


def stats(rows):
    def col(name):
        return np.array([float(r[name]) for r in rows])
    y, p, b, q, opt, cost, regret, miss = map(col,'y point q0 reserve oracle cost regret violated'.split())
    window = np.concatenate([counts(x) for x in miss.reshape(-1,240)])
    base_cost = b+12*np.maximum(y-b,0)
    return dict(days=len(rows),rmse=np.sqrt(np.mean((y-p)**2)),mae=np.mean(abs(y-p)),bias=np.mean(p-y),
                base=b.mean(),reserve=q.mean(),extra=(q-b).mean(),cost=cost.mean(),regret=regret.mean(),
                regret_p95=np.quantile(regret,.95),guard_delta=np.mean((cost-base_cost)/np.maximum(1,opt)),
                misses=int(miss.sum()),daily_rate=miss.mean(),windows=len(window),failed=int((window>=2).sum()),
                worst=int(window.max()),worst_rate=window.max()/30)


def main(out):
    meta = json.loads((out/'manifest.json').read_text())
    assert meta['seeds']==list(range(51001,51011)) and meta['source']=='synthetic'
    for path, digest in meta['sha256'].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/path).read_bytes()).hexdigest()==digest
    cases = {'same','lag50','lag75'}
    common = {'MSE','MSE_INFO','V5','LEAN','COST','BASE','POINT_ACI'}
    expected = {(s,m) for s in cases for m in common} | {('same',m) for m in ('V2','V4','V4_GUARD','MSE2')}
    traces = defaultdict(lambda:defaultdict(list))
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            traces[r['scenario'],r['method']][int(r['seed'])].append(r)
    assert set(traces)==expected
    total, individual, windows, pairs = [], [], [], []
    for (s,m), group in traces.items():
        assert sorted(group)==meta['seeds']
        combined = []
        for seed in meta['seeds']:
            rows = group[seed]
            check(rows)
            for r,ref in zip(rows,traces[s,'MSE'][seed],strict=True):
                assert (r['y'],r['known'])==(ref['y'],ref['known'])
            combined.extend(rows)
            individual.append(dict(scenario=s,method=m,seed=seed,**stats(rows)))
            for i,n in enumerate(counts([int(r['violated']) for r in rows])):
                windows.append(dict(scenario=s,method=m,seed=seed,start=rows[i]['day'],
                    end=rows[i+29]['day'],misses=n,rate=n/30,failed=int(n>=2)))
        total.append(dict(scenario=s,method=m,**stats(combined)))
    draws = np.random.default_rng(51234).integers(0,10,size=(10000,10))
    for s,m in sorted(expected):
        if m=='V5':
            continue
        for metric in ['regret','base','reserve','cost','rmse','failed']:
            # RMSE is paired on per-path RMSE, not pooled RMSE.
            def values(model):
                return np.array([r[metric] for r in individual if r['method']==model and r['scenario']==s])
            d = values('V5')-values(m)
            lo,hi = np.quantile(d[draws].mean(1),[.025,.975])
            pairs.append(dict(scenario=s,reference=m,metric=metric,difference=d.mean(),low=lo,high=hi,
                              wins=int((d<0).sum()),ties=int((d==0).sum()),paths=len(d)))
    for name, data in [('summary',total),('by_seed',individual),('windows',windows),('paired',pairs)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
