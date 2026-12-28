"""Independent accounting and matched V6 comparisons. Only NumPy required."""
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import check, counts, stats, write


def summarize(rows):
    def col(k):
        return np.array([float(r[k]) for r in rows])
    low = col('y')<=5
    protected = col('remaining')>0
    repeat = protected & (col('violated')>0)
    extra = col('extra')
    regret = col('regret')
    return dict(**stats(rows),protected=int(protected.sum()),repeats=int(repeat.sum()),
                low_days=int(low.sum()),low_regret=float(regret[low].sum()/len(rows)),
                low_extra=float(extra[low].sum()/len(rows)),
                low_protected=int((low & protected).sum()))


def main(out):
    meta = json.loads((out/'manifest.json').read_text())
    safety = 'v6/safety.py' in meta['sha256']
    seeds = list(range(62001,62021)) if safety else list(range(61001,61021))
    primary = 'CAP' if safety else 'V6'
    assert meta['seeds']==seeds and meta['source']=='synthetic' and meta['scenario']=='same'
    for path,digest in meta['sha256'].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/path).read_bytes()).hexdigest()==digest
    traces = defaultdict(lambda:defaultdict(list))
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            traces[row['method']][int(row['seed'])].append(row)
    methods = ['MSE','V5','V6','STRICT','FLAT','NO_DISCOUNT','LEAN','JOINT','COST','BASE']
    if safety:
        methods = ['MSE','V5','V6','CAP','RELAX','HARD']
    assert set(traces)==set(methods)
    total, individual, windows, pairs, events = [],[],[],[],[]
    for method in methods:
        assert sorted(traces[method])==seeds
        combined = []
        for seed in seeds:
            rows = traces[method][seed]
            check(rows)
            combined.extend(rows)
            for r,ref in zip(rows,traces['V5'][seed],strict=True):
                assert r['y']==ref['y'] and r['p_low_v5']==ref['p_low_v5']
                assert 0<=float(r['p_low_v5'])<=1
                if method not in ('JOINT','COST','MSE'):
                    assert r['q0']==ref['q0'] and r['point']==ref['point']
            if safety and method in ('CAP','RELAX','HARD'):
                for r,v6 in zip(rows,traces['V6'][seed],strict=True):
                    if not int(r['remaining']):
                        continue
                    q = int(r['reserve'])
                    floor = int(v6['q1'])
                    assert q>=floor and len({r['q'+str(k)] for k in range(1,6)})==1
                    if method=='HARD':
                        assert q==65
                    else:
                        level = .00005 if method=='CAP' else .0002
                        assert q==65 or float(r['survival'])<=level
                        assert q==floor or float(r['prior_survival'])>level
            individual.append(dict(method=method,seed=seed,**summarize(rows)))
            misses = [int(r['violated']) for r in rows]
            for i,n in enumerate(counts(misses)):
                windows.append(dict(method=method,seed=seed,start=rows[i]['day'],end=rows[i+29]['day'],
                                    misses=n,rate=n/30,failed=int(n>=2)))
            prev = -30
            for i,hit in enumerate(misses):
                if not hit:
                    continue
                r = rows[i]
                events.append(dict(method=method,seed=seed,day=r['day'],y=r['y'],reserve=r['reserve'],
                                   previous=rows[prev]['day'] if prev>=0 else '',repeat=int(i-prev<30),
                                   remaining=r['remaining'],p_low_v5=r['p_low_v5']))
                prev = i
        total.append(dict(method=method,**summarize(combined)))
    draws = np.random.default_rng(62234 if safety else 61234).integers(0,len(seeds),size=(10000,len(seeds)))
    for ref in methods:
        if ref==primary:
            continue
        for metric in ('regret','reserve','cost','extra','failed','repeats','low_regret','low_extra'):
            def values(model):
                return np.array([r[metric] for r in individual if r['method']==model])
            delta = values(primary)-values(ref)
            lo,hi = np.quantile(delta[draws].mean(1),[.025,.975])
            pairs.append(dict(reference=ref,metric=metric,difference=delta.mean(),low=lo,high=hi,
                              wins=int((delta<0).sum()),ties=int((delta==0).sum()),paths=len(delta)))
    for name,data in [('summary',total),('by_seed',individual),('windows',windows),('paired',pairs),('events',events)]:
        write(out,name,data)
    print(len(individual)*240,'decisions checked,',len(windows),'windows checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
