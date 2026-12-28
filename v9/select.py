"""Development-only frontier, sensitivity to model assumptions and frozen controls."""
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v7.dp import forecast,replay
from v8.model import PRIOR
from v6.select import V5
from v9.model import World,solve,loss_curve,joint_grid,policy,lower_bound

PRICES = (0,5,10,15,20,25,30,40,55,70,85,95,100,105,110,115,120,125,130,140,
          150,160,180,200,225,250,275,300,350,400,450,500,550,650,750,900,1000,
          1200,1500,1750,2000,2100,2300,2600,3000,4000,5000,7500,10000)
TARGET = 1-.95**(1/20)
BUDGETS = (TARGET,.005,.01,.025,.05,.10,.20,.4,.6,.8,1.)


def development(folder):
    curves,ys,baseline = [],[],[]
    for seed in V5['development']:
        with np.load(folder/f'dev{seed}.npz') as d:
            cash = d['cash'][-240:]
            ys.append(np.round(np.maximum(0,cash[:,0]-cash[:,1]),6))
            baseline.append(d['mse'])
            curves.append(forecast(d['log_size'],PRIOR))
    x,a,b,c = [np.concatenate([d[k][-240:] for d in curves]) for k in range(4)]
    loss,p = loss_curve(a,b,c,curves[0][4])
    return np.stack(ys),float(np.mean(baseline)),x,loss,p


def metrics(table,y):
    q,d = np.array([z for i,path in enumerate(y)
                    for z in replay(table[i*240:(i+1)*240],path)]).T
    miss = q<y.ravel()
    windows = np.lib.stride_tricks.sliding_window_view(miss.reshape(y.shape),30,axis=1).sum(2)
    assert y.max()<=65
    oracle = np.minimum(np.ceil(y),np.floor(y)+12*(y%1)).ravel()
    cost = q+12*np.maximum(0,y.ravel()-q)
    return dict(dev_regret=float(((cost-oracle)/np.maximum(1,oracle)).mean()),
                dev_base=float(table[:,0].mean()),dev_reserve=float(q.mean()),
                dev_failed=int((windows>=2).sum()),dev_repeats=int((miss&(d>0)).sum()),
                dev_bad_paths=int((windows.max(1)>=2).sum()))


def choose(rows,mse):
    def best(candidates):
        return min(candidates,key=lambda r:(r['model_regret'],r['dev_regret']))
    def safe(prob):
        return best([r for r in rows if not r['dev_failed'] and r['risk']<=prob])
    prior = [r for r in rows if r['dev_regret']<mse]
    return dict(V9=safe(TARGET), CAUTIOUS=safe(.001), BALANCED=safe(.025),
                LEAN=best([r for r in rows if not r['dev_failed']]),
                EDGE=min(prior,key=lambda r:(r['risk'],r['dev_regret'])),
                COMPROMISE=best([r for r in rows if r['risk']<=.15]),
                COST=best(rows))


def bounds(rows,mse):
    return [dict(path_failure_budget=b,suite_pass_target=(1-b)**20,
                 lower=lower_bound(rows,b),upper=min((r['model_regret'] for r in rows
                    if r['risk']<=b),default=''),development_mse=mse) for b in BUDGETS]


def main(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    y,mse,x,loss,p = development(folder)
    world = World.fit()
    _,joint = joint_grid(x,p,world.grid,world.model)
    rows = []
    for once in (True,False):
        for price in PRICES:
            r,delta = solve(world,price,once,keep=True)
            table = policy(loss,joint,delta)
            rows.append(dict(**r,**metrics(table,y)))
        print('evaluated',len(rows),flush=True)
    for row in rows:
        row['pareto'] = not any(other['model_regret']<=row['model_regret'] and other['risk']<=row['risk']
            and (other['model_regret']<row['model_regret'] or other['risk']<row['risk']) for other in rows)
    write(out,'frontier',rows)
    write(out,'bounds',bounds(rows,mse))
    models = choose(rows,mse)
    for name,r in models.items():
        print(name,r['price'],r['once'],r['risk'],r['dev_regret'],r['dev_failed'],flush=True)
    anchor = models['V9']
    models['ALTERNATE'] = next(r for r in rows if r['price']==anchor['price'] and r['once']!=anchor['once'])
    (out/'frozen.json').write_text(json.dumps(dict(models=models,development=V5['development'],
        development_mse=mse,target=TARGET,configurations=len(rows)),indent=2,allow_nan=False)+'\n')
    # A subset of nonnegative prices still yields valid, possibly looser lower bounds.
    diagnostics = []
    for n,s,corr in [(25,1.,None),(49,1.,None),(73,1.,None),(49,.95,None),(49,1.05,None),(49,1.,0.)]:
        w = World.fit(n,s,corr)
        sample = [solve(w,k)[0] for k in [0,120,160,220,300,550,1000,1500,2000,2100,2300,2600,4000,7500]]
        diagnostics.append(dict(nodes=n,spread=s,corr=w.model['corr'],unconstrained=sample[0]['no_constraint'],
            lower_suite95=lower_bound(sample,TARGET),lower_path95=lower_bound(sample,.05),
            min_risk_at_dev_mse=max(0.,max((r['objective']-240*mse)/r['price'] for r in sample if r['price']))))
        print(diagnostics[-1],flush=True)
    write(out,'sensitivity',diagnostics)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
