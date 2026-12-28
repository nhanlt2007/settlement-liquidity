"""Recompute decisions, costs, rolling failures, and path-paired intervals."""
from collections import defaultdict
import csv
from datetime import date,timedelta
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
METHODS=('MSE','MSE2','V2','ROLL','MSE_ROLL','MSE2_ROLL','MATCHED','BLEND','FRONTIER','ECON')


def write_table(path, rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def validate(folder):
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    meta=json.loads((folder/'manifest.json').read_text())
    for name,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    assert meta['seeds']==list(range(44001,44011))
    assert meta['source']=='synthetic'
    c=meta['cfg']
    assert [c[k] for k in ['budget_million','step_million','holding','shortage','test_days','window','alpha']]==[65,1,1,12,240,30,.05]
    records=defaultdict(list)
    with gzip.open(folder/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            records[int(r['seed']),r['method']].append(r)
    assert set(records)=={(s,m) for s in meta['seeds'] for m in METHODS}
    windows=[]
    summary=[]
    for s in meta['seeds']:
        ref=records[s,'V2']
        for m in METHODS:
            rows=records[s,m]
            assert len(rows)==240
            misses=[]
            for i,r in enumerate(rows):
                day=date.fromisoformat(r['day'])
                assert day==date(2024,1,1)+timedelta(days=480+i)
                assert date.fromisoformat(r['origin'])==day-timedelta(1)
                assert date.fromisoformat(r['cal_first'])==day-timedelta(120+i%30)
                assert date.fromisoformat(r['train_last'])==day-timedelta(121+i%30)
                assert r['y']==ref[i]['y']
                q=float(r['reserve'])
                assert q.is_integer() and 0<=q<=65
                y=float(r['y'])
                assert y>=0 and math.isfinite(y)
                prior=sum(misses[-29:])
                assert int(r['prior'])==prior
                if m in meta['policies']:
                    p=meta['policies'][m]
                    key='MSE2' if m=='MATCHED' else 'V2'
                    assert r['point']==records[s,key][i]['point']
                    center=float(r['point'])*p['weight']+float(r['seasonal'])*(1-p['weight'])
                    for kind in ['base','guard']:
                        z=p[kind]+p['tilt']*min(1.5,max(-1.5,(center-20)/6))
                        raw=center+float(r['sd'])*(z+min(.45,max(-.45,float(r['skew'])*(z*z-1)/6)))
                        assert float(r[kind])==min(65,max(0,math.floor(raw+.5)))
                    assert q==float(r['guard' if prior else 'base'])
                best=min(k+12*max(0,y-k) for k in range(66))
                cost=q+12*max(0,y-q)
                for v,check in [('cost',cost),('oracle',best),('regret',(cost-best)/max(best,1))]:
                    assert abs(float(r[v])-check)<1e-9
                assert (y>q)==int(r['violated'])
                misses.append(int(y>q))
            counts=[sum(misses[i:i+30]) for i in range(211)]
            for i,num in enumerate(counts):
                windows.append(dict(seed=s,method=m,start=rows[i]['day'],end=rows[i+29]['day'],
                                    days_short=num,rate=num/30,passed=int(num<2)))
            avg=lambda f:float(np.mean([float(r[f]) for r in rows]))
            summary.append(dict(seed=s,method=m,regret=avg("regret"),cost=avg("cost"),
                reserve=avg("reserve"),misses=sum(misses),failed=sum(v>=2 for v in counts),
                worst=max(counts),protected=sum(int(r['prior'])>0 for r in rows)))
    write_table(folder/'windows.csv',windows)
    write_table(folder/'by_seed.csv',summary)
    paths={m:[r for r in summary if r['method']==m] for m in METHODS}
    idx=np.random.default_rng(771).integers(0,10,(10000,10))
    result=[]
    comparisons=[]
    for m,rows in paths.items():
        mean=lambda k:float(np.mean([r[k] for r in rows]))
        total=lambda k:sum(r[k] for r in rows)
        failed=total("failed")
        regret=mean("regret")
        result.append(dict(method=m,regret=regret,cost=mean('cost'),reserve=mean('reserve'),
            misses=total('misses'),days=2400,pass_windows=2110-failed,failed=failed,
            worst=max(r['worst'] for r in rows),joint_pass=int(failed==0 and
                regret<np.mean([r['regret'] for r in paths['MSE']]))))
        for other in METHODS:
            if m==other:
                continue
            delta=np.array([v['regret']-b['regret'] for v,b in zip(rows,paths[other],strict=True)])
            lo,hi=np.quantile(delta[idx].mean(axis=1),[.025,.975])
            comparisons.append(dict(method=m,reference=other,delta=float(delta.mean()),
                percent=float(100*delta.mean()/np.mean([b['regret'] for b in paths[other]])),
                lower=float(lo),upper=float(hi),wins=int((delta<0).sum())))
    write_table(folder/'summary.csv',result)
    write_table(folder/'paired.csv',comparisons)
    print('Verified',sum(len(r) for r in records.values()),'decisions and',len(windows),'windows')
    return result


if __name__=='__main__':
    validate(Path(sys.argv[1]))
