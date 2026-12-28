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


CASES = ('clean','mild','standard','severe','shift')
METHODS = ('MSE','V11','K12','K24','V12','STATIC','NO_TAIL','MSE_INFO','POINT_ACI')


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
        assert len(set(plan[1:]))==1 and plan[1]>=plan[0]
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
    seeds = list(range(121001,121021))
    assert meta['seeds']==seeds and meta['source']=='synthetic' and meta['scenario']==out.name
    assert meta['primary']=='V12' and out.name in CASES
    methods = METHODS
    targets = ['V12','K12']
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
    draws = np.random.default_rng(121234).integers(0,len(seeds),size=(10000,len(seeds)))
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
    for name,data in [('summary',total),('by_seed',individual),('windows',windows),
                      ('paired',pairs),('events',events),('states',states)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


    return total,pairs


def main(out):
    messages = defaultdict(list)
    with gzip.open(out/'messages.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            messages[row['case']].append(row)
    results,info = [],[]
    for case in CASES:
        rows = messages[case]
        assert len(rows)==4800 and len({(r['seed'],r['day']) for r in rows})==4800
        assert all(0<=int(r['bookings'])<=32 and 0<=int(r['tranches'])<=3 for r in rows)
        def mean(key):
            return np.mean([float(r[key]) for r in rows])
        info.append(dict(case=case,bookings=mean('bookings'),tranches=mean('tranches'),
                         actual_cancel=mean('actual_cancel'),estimate_cancel=mean('estimated_cancel'),
                         actual_revision_sd=np.sqrt(mean('actual_revision_var')),
                         estimate_revision_sd=np.sqrt(mean('estimated_revision_var'))))
        total,pairs = audit(out/case)
        v = next(r for r in total if r['method']=='V12')
        ref = total[0]
        pair = next(r for r in pairs if (r['target'],r['reference'],r['metric'])==('V12','MSE','regret'))
        results.append(dict(case=case,mse=ref['regret'],v12=v['regret'],change=v['regret']/ref['regret']-1,
                            low=pair['low'],high=pair['high'],wins=pair['wins'],misses=v['misses'],
                            failed=v['failed'],windows=v['windows'],worst_rate=v['worst_rate'],
                            pass_both=v['pass_both']))
    write(out,'overview',results)
    write(out,'information',info)


if __name__=='__main__':
    main(Path(sys.argv[1]))
