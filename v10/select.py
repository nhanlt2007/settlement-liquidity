"""Select on development paths only. Hold the V9 continuation model fixed."""
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v7.dp import replay
from v9.select import metrics
from v9.model import World,solve,policy,joint_grid
from v10.data import ROOT,DEV,CFG
from v10.forecast import fit,distribution,scores,VARIANTS

PRICES = (0,15,30,55,85,100,120,140,160,200,250,300,400,500,650,850,1000,
          1250,1500,1750,2000,2300,2600,3000,4000,5000)


def evaluate(table,y,loss,p):
    q,d = np.array([z for i,path in enumerate(y)
                    for z in replay(table[i*240:(i+1)*240],path)]).T
    idx = np.arange(len(q)),q
    return dict(**metrics(table,y),forecast_loss=loss[idx].mean(),
                expected_repeats_per_path=p[idx][d>0].sum()/len(y))


def choose(rows,mse):
    def best(candidates):
        return min(candidates,key=lambda r:(r['forecast_loss'],r['dev_regret']))
    safe = [r for r in rows if not r['dev_failed']]
    below = [r for r in rows if r['dev_regret']<mse]
    return dict(V10=best([r for r in safe if r['expected_repeats_per_path']<=.005]),
                BALANCED=best([r for r in safe if r['expected_repeats_per_path']<=.025]),
                LEAN=best(safe),EDGE=min(below,key=lambda r:r['expected_repeats_per_path']),
                COST=best(rows))


def main(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    data = []
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as d:
            data.append((d['features'],d['cash']))
    train = [f for f,_ in data]
    y = np.stack([np.round(np.maximum(0,c[-240:,0]-c[-240:,1]),6) for _,c in data])
    prior = json.loads((ROOT/'v9/results/frozen.json').read_text())
    mse = prior['development_mse']
    pars = fit(data,CFG['transactions_per_day'])
    forecasts = []
    for name in VARIANTS:
        _,_,p,mean = distribution(train,pars,name)
        row = dict(name=name,**scores(y.ravel(),p,mean))
        print(row,flush=True)
        forecasts.append(row)
    write(out,'forecast',forecasts)
    winner = min(forecasts[2:],key=lambda r:r['rps'])['name']
    world = World.fit()
    x,loss,p,_ = distribution(train,pars,winner)
    _,joint = joint_grid(x,p,world.grid,world.model)
    rows = []
    for once in (False,True):
        for price in PRICES:
            _,delta = solve(world,price,once,keep=True)
            table = policy(loss,joint,delta)
            rows.append(dict(name=winner,price=price,once=once,**evaluate(table,y,loss,p)))
    write(out,'frontier',rows)
    models = choose(rows,mse)
    base = prior['models']['V9']
    for method,name in [('V9','LEGACY'),('NET','NET'),('SIZE','SIZE'),('MIX','MIX'),
                        ('MICRO',min(forecasts[4:],key=lambda r:r['rps'])['name']),('MATCHED',winner)]:
        models[method] = dict(name=name,price=base['price'],once=base['once'])
    print(models,flush=True)
    (out/'frozen.json').write_text(json.dumps(dict(models=models,development=DEV,
        development_mse=mse,fit=pars,configurations=len(rows)),indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
