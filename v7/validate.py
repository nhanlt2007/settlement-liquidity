"""One evaluation of all frozen policies on the same original ledger paths."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

from v3.paths import initialize, build, CFG, ROOT
from v5.forecast import curves
from v6.select import V5, OLD
from v6.model import plan, reference
from v7.dp import forecast, kernel, solve, transition, action_table, replay

TEST = range(71001,71021)
FROZEN = ROOT/'v7/results/frozen.json'
V6 = json.loads((ROOT/'v6/results/frozen.json').read_text())['models']['V6']


def policies(frozen):
    week = kernel(V5['parameters'],frozen['transition'])
    result = {}
    for name,r in frozen['models'].items():
        result[name] = solve(week,r['price'],r['shape'],r['padding']),r['price'],r['shape'],False
    result['HARD'] = solve(week,0,hard=True),0,0.,True
    diff,price,shape,_ = result['V7']
    result['MYOPIC'] = np.zeros_like(diff),price,shape,False
    result['PAD'] = solve(week,price,shape,35),price,shape,False
    return result


def tables(size,model,policies):
    x,a,b,c,s = forecast(size,V5['parameters'])
    loss,prob,mean = curves(a[-240:],b[-240:],c[-240:],s)
    _,joint = transition(x[-240:],prob,model)
    plans = {name:action_table(loss,prob,joint,*args) for name,args in policies.items()}
    for name,table in [('V5',reference(loss,prob,mean,OLD)),('V6',plan(loss,prob,mean,V6))]:
        assert (table[:,1:]==table[:,1:2]).all()
        plans[name] = table[:,np.r_[0,np.ones(29,dtype=int)]]
    for name,low,high in [('BASE_DP','V7','V6'),('GUARD_DP','V6','V7')]:
        base = plans[low][:,:1]
        plans[name] = np.column_stack((base,np.maximum(base,plans[high][:,1:])))
    return plans,mean,prob


def simulate(seed,model,policies):
    _,size,cash,rows = build(seed)
    mse = [r for r in rows if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    np.testing.assert_allclose(y,np.maximum(0,cash[-240:,0]-cash[-240:,1]),atol=1e-9,rtol=0)
    plans,mean,prob = tables(size,model,policies)
    plans['MSE'] = np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],30,axis=1)
    for name,table in plans.items():
        for i,(q,rem) in enumerate(replay(table,y)):
            r = mse[i]
            cost = q+12*max(0.,y[i]-q)
            regret = (cost-r['oracle'])/max(1.,r['oracle'])
            if name=='MSE':
                assert abs(regret-r['regret'])<1e-10
            yield dict(method=name,seed=seed,day=r['day'],origin=r['origin'],
                point=r['point'] if name=='MSE' else mean[i],survival=prob[i,q],
                remaining=rem,reserve=q,extra=q-int(table[i,0]),
                **{f'q{k}':int(v) for k,v in enumerate(table[i])},
                y=y[i],violated=int(y[i]>q),cost=cost,oracle=r['oracle'],regret=regret)


def main(out):
    initialize()
    assert (CFG['alpha'],CFG['window'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'],CFG['test_days'],CFG['days'],CFG['calibration'])==(.05,30,65,1,12,1,240,720,120)
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    dp = policies(frozen)
    out.mkdir(parents=True,exist_ok=False)
    paths = ['ledger.py','schema.sql','policy.py','adaptive.py','settings.json','checks/replicate.py',
             'v3/paths.py','v4/model.py','v4/select.py','v5/forecast.py','v5/select.py','v5/results/frozen.json',
             'v6/model.py','v6/select.py','v6/results/frozen.json','v7/PROTOCOL.md',
             'v7/dp.py','v7/select.py','v7/validate.py','v7/results/frozen.json']
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenario='same',
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f:
        writer = None
        for seed in TEST:
            print(seed,flush=True)
            for row in simulate(seed,frozen['transition'],dp):
                if writer is None:
                    writer = csv.DictWriter(f,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
