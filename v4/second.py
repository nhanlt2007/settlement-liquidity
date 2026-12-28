"""Confirm separate cap policies on another ten synthetic histories."""
import csv
import gzip
import json
import hashlib
import sys
import subprocess
from pathlib import Path
import numpy as np

from v3.blend import candidate, paths
from v3.paths import initialize, build, CFG, ROOT
from v4.model import curves, decision_table, apply, band
from v4.rebalance import table, INITIAL

SEEDS=range(47001,47011)
PARAMS=ROOT/'v4/results/caps.json'
ORIGINAL=ROOT/'v3/results/frozen.json'


def run(seed):
    days,size,cash,rows=build(seed)
    models={m:[r for r in rows if r['method']==m] for m in ['MSE','MSE2','V2']}
    ref=models['V2']
    point=np.array([r['point'] for r in ref])
    y=np.array([r['y'] for r in ref])
    lo,hi=candidate(paths(days,size,cash,point,CFG),json.loads(ORIGINAL.read_text())['BLEND'],CFG)
    plans={'V3':np.column_stack([lo]+[hi]*5)}
    for m,trace in models.items():
        plans[m]=np.repeat(np.array([r['reserve'] for r in trace])[:,None],6,axis=1)
    for name in ['V4','DP','ADAPT','MIN']:
        p=INITIAL['models'][name]
        plans[name]=decision_table(*curves(size,point,INITIAL['prior'],p['weight']),p)
    for name,p in json.loads(PARAMS.read_text()).items():
        plans[name]=table(*curves(size,point,INITIAL['prior'],p['weight']),p)
    shadow=list(apply(plans['V3'],y))
    for m,actions in plans.items():
        for i,(q,state,premium) in enumerate(apply(actions,y)):
            r=ref[i]
            cost=q+12*max(0,float(y[i])-q)
            regret=(cost-r['oracle'])/max(1,r['oracle'])
            if m in models:
                assert abs(models[m][i]['regret']-regret)<1e-9
            yield dict(seed=seed,method=m,day=r['day'],origin=r['origin'],
                       train_last=r['train_last'],cal_first=r['cal_first'],
                       remaining=state,reserve=q,extra=premium,
                       **{f'q{k}':int(v) for k,v in enumerate(actions[i])},
                       v3_state=shadow[i][1],on_v3=int(actions[i,band(shadow[i][1])]),
                       y=float(y[i]),violated=int(y[i]>q),cost=cost,oracle=r['oracle'],regret=regret)


def main(folder):
    initialize()
    folder.mkdir(exist_ok=False,parents=True)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    files=[ORIGINAL,PARAMS]+[ROOT/p for p in ('v4/results/frozen.json','v4/model.py','v4/rebalance.py',
        'v4/second.py','v3/blend.py','v3/paths.py','settings.json','ledger.py','schema.sql','policy.py','adaptive.py')]
    meta=dict(source='synthetic',seeds=list(SEEDS),commit=commit,cfg=CFG,sha256={
        str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    (folder/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(folder/'daily.csv.gz','wt',newline='') as f:
        writer=None
        for seed in SEEDS:
            print(seed,flush=True)
            for row in run(seed):
                if writer is None:
                    writer=csv.DictWriter(f,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
