"""Prospective comparison on untouched original settlement simulations."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

from v3.paths import initialize,build,CFG,ROOT
from v7.dp import replay,forecast
from v8.model import PRIOR,signals,plans,project,limits,bellman
from v9.model import World,solve,policy,loss_curve,joint_grid

TEST = range(91001,91021)
FROZEN = ROOT/'v9/results/frozen.json'
V8 = json.loads((ROOT/'v8/results/frozen.json').read_text())['models']['V8']


def prepare(frozen):
    world = World.fit()
    dp = {}
    for name,r in frozen['models'].items():
        metrics,delta = solve(world,r['price'],r['once'],keep=True)
        for key in ('objective','model_regret','risk'):
            assert np.isclose(metrics[key],r[key],atol=1e-10,rtol=1e-9)
        dp[name] = delta
    return world,dp,bellman([V8['price']])


def tables(size,cash,world,dp,previous):
    x,a,b,c,s = forecast(size,PRIOR)
    loss,p = loss_curve(a[-240:],b[-240:],c[-240:],s)
    _,joint = joint_grid(x[-240:],p,world.grid,world.model)
    result = {m:policy(loss,joint,delta) for m,delta in dp.items()}
    data = signals(size,cash)
    result['V7'] = plans(data,previous)[V8['price']]
    result['V8'] = project(result['V7'],limits(data,V8))
    # Isolate changes in the two phases without reducing an active guard below base.
    for name,base,high in [('BASE_DP','V9','V8'),('GUARD_DP','V8','V9')]:
        q0 = result[base][:,:1]
        result[name] = np.column_stack((q0,np.maximum(q0,result[high][:,1:])))
    return result,data['mean'],p


def simulate(seed,prepared):
    _,size,cash,rows = build(seed)
    mse = [r for r in rows if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    np.testing.assert_allclose(y,np.maximum(0,cash[-240:,0]-cash[-240:,1]),atol=1e-9,rtol=0)
    plans,mean,p = tables(size,cash,*prepared)
    plans['MSE'] = np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],30,axis=1)
    for name,table in plans.items():
        for i,(q,rem) in enumerate(replay(table,y)):
            r = mse[i]
            cost = q+12*max(0.,y[i]-q)
            regret = (cost-r['oracle'])/max(1.,r['oracle'])
            if name=='MSE':
                assert abs(regret-r['regret'])<1e-10
            yield dict(method=name,seed=seed,day=r['day'],origin=r['origin'],
                point=r['point'] if name=='MSE' else mean[i],survival=p[i,q],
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
             'v9/PROTOCOL.md','v9/model.py','v9/select.py','v9/validate.py','v9/results/frozen.json']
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
