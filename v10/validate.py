"""Paired original MSE, V9 and frozen V10 on previously unused paths."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

from v3.paths import initialize,CFG,ROOT
from ledger import cash_target,replay as reconcile
from checks.replicate import Skip
from policy import evaluate
from v7.dp import replay
from v9.model import World,solve,policy,joint_grid
from v10.data import path
from v10.forecast import distribution

TEST = range(101001,101021)
FROZEN = ROOT/'v10/results/frozen.json'


def prepare(frozen):
    world = World.fit()
    dp = {}
    groups = {}
    for method,r in frozen['models'].items():
        key = r['price'],r['once']
        if key not in dp:
            dp[key] = solve(world,*key,keep=True)[1]
        groups.setdefault(r['name'],{})[method] = key
    return world,dp,groups,frozen['fit']


def tables(features,world,dp,groups,pars):
    for name,methods in groups.items():
        x,loss,p,mean = distribution([features],pars,name)
        _,joint = joint_grid(x,p,world.grid,world.model)
        for method,key in methods.items():
            yield method,policy(loss,joint,dp[key]),mean,p


def simulate(seed,prepared):
    days,cash,batches,labels,features = path(seed)
    f,_ = reconcile(batches,labels,480,'base',CFG,Skip())
    target = cash_target(cash,480,'base')
    mse = [r for r in evaluate('base',days,f,target,CFG) if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    np.testing.assert_allclose(y,np.maximum(0,cash[-240:,0]-cash[-240:,1])/1e6,atol=1e-9,rtol=0)
    plans = list(tables(features,*prepared))
    p9 = next(p for name,_,_,p in plans if name=='V9')
    # Diagnostic survival for MSE decisions uses the V9 distribution only.
    plans.append(('MSE',np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],30,axis=1),
                  np.array([r['point'] for r in mse]),p9))
    for name,table,mean,p in plans:
        rps = ((p-(y[:,None]>np.arange(66)))**2).sum(1)
        for i,(q,rem) in enumerate(replay(table,y)):
            r = mse[i]
            cost = q+12*max(0.,y[i]-q)
            regret = (cost-r['oracle'])/max(1.,r['oracle'])
            if name=='MSE':
                assert abs(regret-r['regret'])<1e-10
            yield dict(method=name,seed=seed,day=r['day'],origin=r['origin'],
                point=mean[i],rps=rps[i] if name!='MSE' else '',survival=p[i,q],
                repeat_probability=p[i,q] if rem>0 else 0.,
                remaining=rem,reserve=q,extra=q-int(table[i,0]),
                **{f'q{k}':int(v) for k,v in enumerate(table[i])},
                y=y[i],violated=int(y[i]>q),cost=cost,oracle=r['oracle'],regret=regret)


def main(out):
    initialize()
    assert (CFG['alpha'],CFG['window'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'],CFG['test_days'],CFG['days'],CFG['calibration'])==(.05,30,65,1,12,1,240,720,120)
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    prepared = prepare(frozen)
    out.mkdir(parents=True,exist_ok=False)
    paths = ['ledger.py','schema.sql','policy.py','adaptive.py','settings.json','checks/replicate.py',
             'v3/paths.py','v4/model.py','v4/select.py','v5/forecast.py','v5/select.py','v5/results/frozen.json',
             'v6/model.py','v6/select.py','v7/dp.py','v7/results/frozen.json','v8/model.py','v8/results/frozen.json',
             'v9/model.py','v9/select.py','v9/results/frozen.json','v10/PROTOCOL.md','v10/data.py',
             'v10/forecast.py','v10/select.py','v10/validate.py','v10/results/frozen.json']
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenario='same',
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f:
        writer = None
        for seed in TEST:
            print(seed,flush=True)
            for row in simulate(seed,prepared):
                if writer is None:
                    writer = csv.DictWriter(f,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
