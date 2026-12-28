"""Reconstruct every action from logged alternatives and audit all rolling windows."""
import csv
from collections import defaultdict
from datetime import date,timedelta
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
METHODS=['V4','V3','MSE','MSE2','V2','MATCHED','GUARD_ONLY','BASE_ONLY','ADAPT','DP','LOW','MIN']


def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def audit(out):
    if not __debug__:
        raise RuntimeError('Run without -O')
    meta=json.loads((out/'manifest.json').read_text())
    for name,digest in meta['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    seeds=meta['seeds']
    second=seeds==list(range(47001,47011))
    third=seeds==list(range(48001,48011))
    assert second or third or seeds==list(range(46001,46011))
    methods=(['V4','V3','MSE','MSE2','V2','DP','ADAPT','MIN','CAP','CAP_SAFE','CAP_LOW']
             if second or third else METHODS)
    if third:
        methods=methods+[m+"_PLUS" for m in ("V4","DP","CAP","MIN","CAP_LOW")]
    grouped=defaultdict(list)
    with gzip.open(out/'daily.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            grouped[int(row['seed']),row['method']].append(row)
    assert set(grouped)=={(s,m) for s in seeds for m in methods}
    windows=[]
    per=[]
    for seed in seeds:
        old=grouped[seed,'V3']
        for method in methods:
            rows=grouped[seed,method]
            assert len(rows)==240
            misses=[]
            reserve=[]
            extras=[]
            paired=[]
            for i,r in enumerate(rows):
                d=date.fromisoformat(r['day'])
                assert d==date(2024,1,1)+timedelta(480+i)
                assert date.fromisoformat(r['origin'])==d-timedelta(1)
                assert date.fromisoformat(r['cal_first'])==d-timedelta(120+i%30)
                assert date.fromisoformat(r['train_last'])==d-timedelta(121+i%30)
                y=float(r['y'])
                assert y>=0 and r['y']==old[i]['y']
                q=int(r['reserve'])
                alts=[int(r['q'+str(j)]) for j in range(6)]
                assert 0<=min(alts)<=max(alts)<=65
                assert min(alts)==alts[0]
                if method.endswith("_PLUS"):
                    orig=grouped[seed,method[:-5]][i]
                    assert alts==[int(orig["q0"])]+[min(65,int(orig[f"q{j}"])+1) for j in range(1,6)]
                state=max([0]+[30-i+j for j in range(max(0,i-29),i) if misses[j]])
                assert state==int(r['remaining'])
                assert q==alts[(state+5)//6]
                assert int(r['extra'])==q-alts[0]
                if state:
                    extras.append(q-alts[0])
                    reserve.append(q)
                v3state=int(old[i]['remaining'])
                assert v3state==int(r['v3_state'])
                assert int(r['on_v3'])==alts[(v3state+5)//6]
                if v3state:
                    paired.append(int(r['on_v3']))
                misses.append(int(y>q))
                assert int(r['violated'])==misses[-1]
                opt=min(v+12*max(0,y-v) for v in range(66))
                cost=q+12*max(0,y-q)
                for col,val in [('cost',cost),('oracle',opt),('regret',(cost-opt)/max(opt,1))]:
                    assert abs(float(r[col])-val)<1e-9
            counts=[sum(misses[i:i+30]) for i in range(211)]
            for j,num in enumerate(counts):
                windows.append(dict(seed=seed,method=method,start=rows[j]['day'],end=rows[j+29]['day'],
                                    misses=num,rate=num/30,passed=int(num<=1)))
            # Retrospective lower bound: even an oracle cannot reduce q below q0.
            floor=sum(max(0,int(r['q0'])-float(r['oracle']))/max(1,float(r['oracle'])) for r in rows)/240
            per.append(dict(floor=floor,seed=seed,method=method,regret=sum(float(r['regret']) for r in rows)/240,
                cost=sum(float(r['cost']) for r in rows)/240,misses=sum(misses),
                failed=sum(x>=2 for x in counts),worst=max(counts),
                guarded=len(extras),extra=sum(extras),guarded_capital=sum(reserve),
                v3_days=len(paired),on_v3=sum(paired)))
    write(out/'windows.csv',windows)
    write(out/'by_seed.csv',per)
    summary=[]
    compare=[]
    groups={m:[r for r in per if r['method']==m] for m in methods}
    indexes=np.random.default_rng(904).integers(0,len(seeds),size=(10000,len(seeds)))
    mse=np.mean([r['regret'] for r in groups['MSE']])
    for m,rows in groups.items():
        total=lambda k:sum(r[k] for r in rows)
        mean=lambda k:total(k)/len(rows)
        def divide(x,k):
            return total(x)/total(k) if total(k) else None
        summary.append(dict(method=m,regret=mean('regret'),floor=mean('floor'),cost=mean('cost'),
            misses=total('misses'),failed=total('failed'),passed=2110-total('failed'),
            worst=max(r['worst'] for r in rows),guard_days=total('guarded'),
            premium=divide('extra','guarded'),premium_daily=total('extra')/2400,
            reserve_active=divide('guarded_capital','guarded'),on_v3=divide('on_v3','v3_days'),
            joint=int(total('failed')==0 and mean('regret')<mse)))
        for ref,baseline in groups.items():
            if ref==m:
                continue
            diff=np.array([r['regret']-b['regret'] for r,b in zip(rows,baseline,strict=True)])
            lo,hi=np.quantile(diff[indexes].mean(1),[.025,.975])
            compare.append(dict(method=m,reference=ref,delta=float(diff.mean()),lower=float(lo),upper=float(hi),
                percent=float(100*diff.mean()/np.mean([r["regret"] for r in baseline])),wins=int((diff<0).sum())))
    write(out/'summary.csv',summary)
    write(out/'paired.csv',compare)
    print('Verified',sum(map(len,grouped.values())),'decisions and',len(windows),'windows')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
