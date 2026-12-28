"""Reconstruct per-day costs, verify the full state index, and count all windows."""
from collections import defaultdict
import csv
from datetime import date,timedelta
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

from v5.audit import counts,write
from v6.audit import summarize

from v7.bounds import hindsight


def check(rows,ref):
    assert len(rows)==len(ref)==240
    last = -30
    for i,(r,b) in enumerate(zip(rows,ref)):
        today = date(2024,1,1)+timedelta(days=480+i)
        assert r['day']==str(today) and r['origin']==str(today-timedelta(days=1))
        assert r['y']==b['y'] and float(r['point'])>=0
        state = max(0,last+30-i)
        assert int(r['remaining'])==state
        plan = [int(r['q'+str(k)]) for k in range(30)]
        q = int(r['reserve'])
        assert 0<=min(plan)<=max(plan)<=65 and plan[state]==q
        assert q-plan[0]==int(r['extra'])
        if r['method']=='HARD':
            assert min(plan[1:])==65
        y = float(r['y'])
        assert y>=0 and int(r['violated'])==int(y>q)
        if y>q:
            last = i
        cost = q+12*max(0,y-q)
        opt = min(v+12*max(0,y-v) for v in range(66))
        for key,value in [('cost',cost),('oracle',opt),('regret',(cost-opt)/max(1,opt))]:
            assert abs(float(r[key])-value)<1e-9


def audit(out):
    meta = json.loads((out/'manifest.json').read_text())
    seeds = list(range(111001,111021))
    assert meta['seeds']==seeds and meta['source']=='synthetic' and meta['scenario']==out.name
    assert meta['primary']=='S3_K12' and meta['booked']==24
    common = ['MSE','MSE_INFO','POINT_ACI']
    if out.name=='scheduled':
        methods = common+[f'S{s}_K{k}' for s in (0,2,3,4) for k in (0,2,4,6,8,12,16,24,32,48)]
        targets = ['S3_K12']
    else:
        methods = common+['V10','HISTORY','BOOK']
        targets = ['HISTORY','BOOK']
    for p,h in meta['sha256'].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/p).read_bytes()).hexdigest()==h
    traces = defaultdict(lambda:defaultdict(list))
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            traces[r['method']][int(r['seed'])].append(r)
    assert set(traces)==set(methods)
    total,individual,windows,pairs,events,states = [],[],[],[],[],[]
    for m in methods:
        assert sorted(traces[m])==seeds
        combined = []
        for seed in seeds:
            rows = traces[m][seed]
            check(rows,traces['MSE'][seed])
            combined.extend(rows)
            individual.append(dict(method=m,seed=seed,**summarize(rows)))
            misses = [int(r['violated']) for r in rows]
            for i,n in enumerate(counts(misses)):
                windows.append(dict(method=m,seed=seed,start=rows[i]['day'],end=rows[i+29]['day'],
                                    misses=n,rate=n/30,failed=int(n>=2)))
            prev = -30
            for i,r in enumerate(rows):
                if not misses[i]:
                    continue
                events.append(dict(method=m,seed=seed,day=r['day'],y=r['y'],reserve=r['reserve'],
                    previous=rows[prev]['day'] if prev>=0 else '',repeat=int(i-prev<30),remaining=r['remaining']))
                prev = i
        opt = [hindsight([float(r['y']) for r in path],[int(r['q0']) for r in path])
               for path in traces[m].values()]
        summary = summarize(combined)
        bad = sum(r['failed']>0 for r in individual if r['method']==m)
        total.append(dict(method=m,**summary,bad_paths=bad,hindsight_floor=float(np.mean(opt)),
                          pass_both=int(m!='MSE' and summary['regret']<total[0]['regret'] and not bad)))
        for d in range(30):
            group = [r for r in combined if int(r['remaining'])==d]
            if group:
                states.append(dict(method=m,remaining=d,days=len(group),
                    misses=sum(int(r['violated']) for r in group),
                    **{k:np.mean([float(r[k]) for r in group]) for k in ('q0','reserve','extra','regret')}))
    draws = np.random.default_rng(111234).integers(0,len(seeds),size=(10000,len(seeds)))
    for target in targets:
        for ref in methods:
            if ref==target:
                continue
            for metric in ('regret','reserve','cost','extra','failed','repeats','low_regret','base','rmse'):
                def values(model):
                    return np.array([r[metric] for r in individual if r['method']==model])
                delta = values(target)-values(ref)
                lo,hi = np.quantile(delta[draws].mean(1),[.025,.975])
                pairs.append(dict(target=target,reference=ref,metric=metric,difference=delta.mean(),low=lo,high=hi,
                                  wins=int((delta<0).sum()),ties=int((delta==0).sum()),paths=len(delta)))
    if out.name=='scheduled':
        threshold = []
        for s in (0,2,3,4):
            grid = [r for r in total if r['method'].startswith(f'S{s}_K')]
            wins = [int(r['method'].split('_K')[1]) for r in grid if r['pass_both']]
            threshold.append(dict(tranches=s,minimum_tested=min(wins,default=''),
                                  passing_counts=' '.join(map(str,wins))))
        write(out,'threshold',threshold)
    for name,data in [('summary',total),('by_seed',individual),('windows',windows),
                      ('paired',pairs),('events',events),('states',states)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


if __name__=='__main__':
    for scenario in ('original','scheduled'):
        audit(Path(sys.argv[1])/scenario)
