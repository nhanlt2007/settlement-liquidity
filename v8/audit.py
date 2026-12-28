"""Independent accounting, quantile scoring and post-hoc bounds."""
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import counts,write
from v6.audit import summarize
from v6.report import perfect_guard
from v7.audit import check
from v7.bounds import hindsight

METHODS = ('MSE','V6','V7','V8','STRICT','BALANCED','LOW_BASE','LEAN','NEAR','COST',
           'MARGIN','RAW','GLOBAL','FLAT','NO_CAP','NO_FLOOR','Q_ONLY')


def quantiles(folder,traces,seeds):
    with gzip.open(folder/'forecast.csv.gz','rt') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==len(seeds)*240
    for i,row in enumerate(rows):
        seed = seeds[i//240]
        r = traces['V8'][seed][i%240]
        assert (row['seed'],row['day'],row['origin'],row['y'])==(str(seed),r['day'],r['origin'],r['y'])
        assert int(row['band']) in range(3) and 0<=int(row['history'])<=120
        lo,hi,safe,base = [int(row[k]) for k in ('lower','upper','safe','raw_base')]
        assert 0<=lo<=hi<=65 and int(r['q0'])==max(lo,min(hi,base))
        v7 = traces['V7'][seed][i%240]
        assert int(v7['q0'])==base
        for d in range(1,30):
            key = 'q'+str(d)
            assert int(r[key])==max(int(v7[key]),safe,int(r['q0']))
    scores,changes = [],[]
    for band in ('all','0','1','2'):
        group = [r for r in rows if band=='all' or r['band']==band]
        if not group:
            continue
        def col(k):
            return np.array([float(r[k]) for r in group])
        y = col('y')
        changes.append(dict(band=band,days=len(group),floor_raised=int(sum(col('lower')>col('raw_base'))),
            cap_lowered=int(sum(col('upper')<col('raw_base'))),average_history=col('history').mean(),
            average_shift=col('location').mean(),average_scale=col('scale').mean()))
        for mode in ('raw','global','state'):
            previous = np.zeros_like(y)
            for level in (50,90,95,99):
                q = col(f'{mode}_{level}')
                assert np.all((previous<=q)&(q<=65))
                previous = q
                p = level/100
                scores.append(dict(band=band,mode=mode,level=p,days=len(group),
                    coverage=float(np.mean(y<=q)),mean_quantile=q.mean(),
                    pinball=float(np.mean(np.maximum(p*(y-q),(p-1)*(y-q))))))
    write(folder,'quantiles',scores)
    write(folder,'adjustments',changes)


def main(out):
    meta = json.loads((out/'manifest.json').read_text())
    second = 'v8/second.py' in meta['sha256']
    seeds = list(range(82001,82021)) if second else list(range(81001,81021))
    methods = ('MSE','V7','V8','NO_FLOOR','INTEGRATED','CAUTIOUS','TRADE','EDGE','UNCAL','POST') if second else METHODS
    primary = 'INTEGRATED' if second else 'V8'
    assert meta['seeds']==seeds and meta['source']=='synthetic' and meta['scenario']=='same'
    for p,h in meta['sha256'].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/p).read_bytes()).hexdigest()==h
    traces = defaultdict(lambda:defaultdict(list))
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            traces[r['method']][int(r['seed'])].append(r)
    assert set(traces)==set(methods)
    quantiles(out,traces,seeds)
    bounds = []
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
        total.append(dict(method=m,**summarize(combined)))
        if m!='MSE':
            def bound(path):
                return hindsight([float(r['y']) for r in path],[int(r['q0']) for r in path])
            paths = list(traces[m].values())
            bounds.append(dict(method=m,floor_only=np.mean([bound(path) for path in paths]),
                               guard_only=np.mean([perfect_guard(path) for path in paths])))
        for d in range(30):
            group = [r for r in combined if int(r['remaining'])==d]
            if group:
                states.append(dict(method=m,remaining=d,days=len(group),
                    misses=sum(int(r['violated']) for r in group),
                    **{k:np.mean([float(r[k]) for r in group]) for k in ('q0','reserve','extra','regret','survival')}))
    draws = np.random.default_rng(82234 if second else 81234).integers(0,len(seeds),size=(10000,len(seeds)))
    for ref in methods:
        if ref==primary:
            continue
        for metric in ('regret','reserve','cost','extra','failed','repeats','low_regret','base'):
            def values(model):
                return np.array([r[metric] for r in individual if r['method']==model])
            delta = values(primary)-values(ref)
            lo,hi = np.quantile(delta[draws].mean(1),[.025,.975])
            pairs.append(dict(reference=ref,metric=metric,difference=delta.mean(),low=lo,high=hi,
                              wins=int((delta<0).sum()),ties=int((delta==0).sum()),paths=len(delta)))
    for name,data in [('summary',total),('by_seed',individual),('windows',windows),
                      ('paired',pairs),('events',events),('states',states),('hindsight',bounds)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
