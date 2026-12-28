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

METHODS = ('MSE','V5','V6','V7','STRICT','BALANCED','LEAN','NEAR','COST',
           'HARD','MYOPIC','PAD','BASE_DP','GUARD_DP')


def check(rows,ref):
    assert len(rows)==len(ref)==240
    last = -30
    for i,(r,b) in enumerate(zip(rows,ref)):
        today = date(2024,1,1)+timedelta(days=480+i)
        assert r['day']==str(today) and r['origin']==str(today-timedelta(days=1))
        assert r['y']==b['y'] and float(r['point'])>=0
        assert 0<=float(r['survival'])<=1+1e-12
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


def main(out):
    meta = json.loads((out/'manifest.json').read_text())
    seeds = list(range(71001,71021))
    assert meta['seeds']==seeds and meta['source']=='synthetic' and meta['scenario']=='same'
    for p,h in meta['sha256'].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/p).read_bytes()).hexdigest()==h
    traces = defaultdict(lambda:defaultdict(list))
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            traces[r['method']][int(r['seed'])].append(r)
    assert set(traces)==set(METHODS)
    total,individual,windows,pairs,events,states = [],[],[],[],[],[]
    for m in METHODS:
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
        total.append(dict(method=m,**summarize(combined)))
        for d in range(30):
            group = [r for r in combined if int(r['remaining'])==d]
            if group:
                states.append(dict(method=m,remaining=d,days=len(group),
                    misses=sum(int(r['violated']) for r in group),
                    **{k:np.mean([float(r[k]) for r in group]) for k in ('q0','reserve','extra','regret','survival')}))
    draws = np.random.default_rng(71234).integers(0,len(seeds),size=(10000,len(seeds)))
    for ref in METHODS:
        if ref=='V7':
            continue
        for metric in ('regret','reserve','cost','extra','failed','repeats','low_regret','base'):
            def values(model):
                return np.array([r[metric] for r in individual if r['method']==model])
            delta = values('V7')-values(ref)
            lo,hi = np.quantile(delta[draws].mean(1),[.025,.975])
            pairs.append(dict(reference=ref,metric=metric,difference=delta.mean(),low=lo,high=hi,
                              wins=int((delta<0).sum()),ties=int((delta==0).sum()),paths=len(delta)))
    for name,data in [('summary',total),('by_seed',individual),('windows',windows),
                      ('paired',pairs),('events',events),('states',states)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
