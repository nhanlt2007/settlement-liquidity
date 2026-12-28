"""Reconstruct per-day costs, verify the full state index, and count all windows."""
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

from v7.audit import check
from v7.bounds import hindsight

METHODS = ('MSE','V9','V10','NET','SIZE','MIX','MICRO','MATCHED','BALANCED','LEAN','EDGE','COST')


def quality(rows):
    err = np.array([float(r['point'])-float(r['y']) for r in rows])
    values = [float(r['rps']) for r in rows if r['rps']]
    assert len(values)==(0 if rows[0]['method']=='MSE' else len(rows))
    assert all(0<=x<=66 for x in values)
    return dict(error_sd=err.std(),rps=np.mean(values) if values else '')


def diagnostic(rows,method):
    active = [r for r in rows if int(r['remaining'])>0]
    for r in rows:
        assert float(r['repeat_probability'])==(float(r['survival']) if int(r['remaining']) else 0.)
    prob = np.array([float(r['repeat_probability']) for r in active])
    hit = np.array([int(r['violated']) for r in active])
    return dict(method=method,active_days=len(active),observed=int(hit.sum()),predicted=prob.sum(),
        brier=float(np.mean((prob-hit)**2)) if active else '',
        constant_zero_brier=float(hit.mean()) if active else '')


def main(out):
    meta = json.loads((out/'manifest.json').read_text())
    seeds = list(range(101001,101021))
    assert meta['seeds']==seeds and meta['source']=='synthetic' and meta['scenario']=='same'
    for p,h in meta['sha256'].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/p).read_bytes()).hexdigest()==h
    traces = defaultdict(lambda:defaultdict(list))
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            traces[r['method']][int(r['seed'])].append(r)
    assert set(traces)==set(METHODS)
    total,individual,windows,pairs,events,states = [],[],[],[],[],[]
    diagnostics = []
    for m in METHODS:
        assert sorted(traces[m])==seeds
        combined = []
        for seed in seeds:
            rows = traces[m][seed]
            check(rows,traces['MSE'][seed])
            combined.extend(rows)
            individual.append(dict(method=m,seed=seed,**summarize(rows),**quality(rows)))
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
        diagnostics.append(diagnostic(combined,m))
        opt = [hindsight([float(r['y']) for r in path],[int(r['q0']) for r in path])
               for path in traces[m].values()]
        bad_paths = sum(r['failed']>0 for r in individual if r['method']==m)
        total.append(dict(method=m,**summarize(combined),**quality(combined),bad_paths=bad_paths,
                          hindsight_floor=float(np.mean(opt))))
        for d in range(30):
            group = [r for r in combined if int(r['remaining'])==d]
            if group:
                states.append(dict(method=m,remaining=d,days=len(group),
                    misses=sum(int(r['violated']) for r in group),
                    **{k:np.mean([float(r[k]) for r in group]) for k in ('q0','reserve','extra','regret','survival')}))
    draws = np.random.default_rng(101234).integers(0,len(seeds),size=(10000,len(seeds)))
    for ref in METHODS:
        if ref=='V10':
            continue
        for metric in ('regret','reserve','cost','extra','failed','repeats','low_regret','base','rmse','error_sd','rps'):
            if ref=='MSE' and metric=='rps':
                continue
            def values(model):
                return np.array([r[metric] for r in individual if r['method']==model])
            delta = values('V10')-values(ref)
            lo,hi = np.quantile(delta[draws].mean(1),[.025,.975])
            pairs.append(dict(reference=ref,metric=metric,difference=delta.mean(),low=lo,high=hi,
                              wins=int((delta<0).sum()),ties=int((delta==0).sum()),paths=len(delta)))
    for name,data in [('repeat_risk',diagnostics),('summary',total),('by_seed',individual),('windows',windows),
                      ('paired',pairs),('events',events),('states',states)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
