"""Choose the lowest-regret feasible policy on development paths only."""
import csv
from datetime import date,timedelta
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
from v3.blend import candidate, paths

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/"settings.json").read_text())
SEEDS = [*range(41001,41006),*range(42001,42006),*range(43001,43006)]


def evaluate(folder):
    days=[(date(2024,1,1)+timedelta(i)).isoformat() for i in range(CFG['days'])]
    features=[]
    target=[]
    for seed in SEEDS:
        with np.load(folder/f'dev{seed}.npz') as d:
            features.append(paths(days,d['log_size'],d['cash'],d['point'],CFG))
            target.append(np.maximum(0,d['cash'][-CFG['test_days']:,0]-d['cash'][-CFG['test_days']:,1]))
    y=np.array(target)
    x=np.concatenate(features)
    q=np.arange(66)
    oracle=(q+12*np.maximum(0,y[:,:,None]-q)).min(2)
    # With a strict 5% limit on 30-day windows, the latest miss is sufficient.
    assert CFG['window']==30 and CFG['alpha']==.05 and CFG['budget_million']==65
    assert CFG['holding']==1 and CFG['shortage']==12 and CFG['step_million']==1
    for weight,base,guard,tilt in product([.2,.4,.6,.8,1.0],
            [1.45,1.6,1.75,1.9,2.05,2.2,2.35,2.5],
            [1.9,2.1,2.3,2.5,2.75,3.,3.25,3.5,3.75,4.,4.25],[-.1,0.,.1,.2,.3]):
        if guard<=base:
            continue
        settings=dict(weight=weight,base=base,guard=guard,tilt=tilt)
        lo,hi=(a.reshape(y.shape) for a in candidate(x,settings,CFG))
        previous=np.full(len(y),-30)
        reserve=np.empty_like(y)
        for t in range(y.shape[1]):
            reserve[:,t]=np.where(t-previous<30,hi[:,t],lo[:,t])
            previous=np.where(y[:,t]>reserve[:,t],t,previous)
        missed=y>reserve
        counts=np.lib.stride_tricks.sliding_window_view(missed,30,axis=1).sum(2)
        cost=reserve+12*np.maximum(0,y-reserve)
        regret=(cost-oracle)/np.maximum(1,oracle)
        yield dict(**settings,regret=float(regret.mean()),cost=float(cost.mean()),
            misses=int(missed.sum()),failed=int((counts>=2).sum()),worst=int(counts.max()))


def main(folder, output):
    rows=list(evaluate(folder))
    output.mkdir(parents=True,exist_ok=True)
    with (output/'selection.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    # Safety-first. Add a conservative buffer to the minimum empirically
    # feasible multiplier, independent of any holdout result.
    best=lambda cond:min((r for r in rows if cond(r)),key=lambda r:r['regret'])
    policies={
        'BLEND':best(lambda r:r['failed']==0 and r['guard']-1.5*abs(r["tilt"])>=3.75),
        'FRONTIER':best(lambda r:r['failed']==0),
        'ECON':best(lambda r:True),
    }
    (output/'frozen.json').write_text(json.dumps(policies,indent=2)+'\n')
    print(policies)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
