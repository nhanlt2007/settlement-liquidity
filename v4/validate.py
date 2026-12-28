"""Evaluate once on pre-specified new simulations, without any parameter search."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from v3.paths import build, initialize, CFG, ROOT
from v3.blend import candidate, paths
from v4.model import apply, band, curves, decision_table


TEST=range(46001,46011)
FROZEN=ROOT/'v4/results/frozen.json'
V3=ROOT/'v3/results/frozen.json'


def simulate(seed,frozen):
    days,size,cash,rows=build(seed)
    models={m:[r for r in rows if r['method']==m] for m in ['MSE','MSE2','V2']}
    ref=models['V2']
    point=np.array([r['point'] for r in ref])
    y=np.array([r['y'] for r in ref])
    old=candidate(paths(days,size,cash,point,CFG), json.loads(V3.read_text())['BLEND'], CFG)
    v3=np.column_stack([old[0]]+[old[1]]*5)
    plans=dict(V3=v3)
    for m,trace in models.items():
        assert all(a['day']==b['day'] and a['y']==b['y'] for a,b in zip(trace,ref,strict=True))
        plans[m]=np.repeat(np.array([r['reserve'] for r in trace])[:,None],6,axis=1)
    cache={}
    for m,params in frozen['models'].items():
        weight=params['weight']
        if weight not in cache:
            cache[weight]=curves(size,point,frozen["prior"],weight)
        plans[m]=decision_table(*cache[weight],params)
    # Keep base decisions or guards fixed to isolate the post-miss change.
    plans['GUARD_ONLY']=np.column_stack((v3[:,0],np.maximum(v3[:,0:1],plans['V4'][:,1:])))
    plans['BASE_ONLY']=np.column_stack((plans['V4'][:,0],np.maximum(plans['V4'][:,0:1],v3[:,1:])))
    params=frozen['models']['V4']
    alternative=np.array([r['point'] for r in models['MSE2']])
    plans["MATCHED"]=decision_table(*curves(size,alternative,frozen["prior"],params["weight"]),params)
    # Paired comparison on identical V3 dates, not a replacement for full replay.
    shadow=list(apply(v3,y))
    for name,actions in plans.items():
        for i,(q,state,premium) in enumerate(apply(actions,y)):
            r=ref[i]
            actual=float(y[i])
            cost=q+12*max(0,actual-q)
            regret=(cost-r['oracle'])/max(1,r['oracle'])
            if name in models:
                assert abs(models[name][i]['regret']-regret)<1e-8
            yield dict(seed=seed,method=name,day=r['day'],origin=r['origin'],
                       train_last=r['train_last'],cal_first=r['cal_first'],
                       remaining=state,reserve=q,extra=premium,
                       **{f'q{k}':int(v) for k,v in enumerate(actions[i])},
                       v3_state=shadow[i][1],on_v3=int(actions[i,band(shadow[i][1])]),
                       y=actual,violated=int(actual>q),cost=cost,oracle=r['oracle'],regret=regret)


def main(out):
    initialize()
    assert (CFG['alpha'],CFG['window'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'],CFG['test_days'])==(.05,30,65,1,12,1,240)
    frozen=json.loads(FROZEN.read_text())
    assert not set(TEST).intersection(frozen['dev_seeds'])
    out.mkdir(parents=True,exist_ok=False)
    files=[V3,FROZEN]+[ROOT/f for f in ('policy.py','adaptive.py','settings.json','schema.sql',
        'ledger.py','v3/paths.py','v3/blend.py','v4/data.py','v4/model.py','v4/select.py','v4/validate.py')]
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta=dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,sha256={
        str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f:
        writer=None
        for seed in TEST:
            print(seed,flush=True)
            for row in simulate(seed,frozen):
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
