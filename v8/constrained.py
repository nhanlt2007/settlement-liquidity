"""Follow-up: constrain the Bellman minimization itself, not just its output."""
from pathlib import Path
import csv
import json
import sys
import numpy as np

from v5.forecast import calendar,curves
from v6.select import V5
from v7.dp import GRID,PREV,DAYS,kernel,penalties,objectives,transition
from v8.model import PRIOR,MODEL,signals,calibrated,quantile,multiplier


def profile():
    f = PRIOR['filter']
    c = calendar(7)
    out = np.repeat(c@f['out'],len(GRID))
    mu = np.repeat(c@f['income'],len(GRID))+np.tile(GRID,7)
    mean = curves(out,mu,np.full_like(mu,MODEL['log_sd']),f['pay_sd'])[2]
    return kernel(PRIOR,MODEL),mean.reshape(7,-1)


def ceiling(prob,mean,params):
    return quantile(prob,params['cap']*multiplier({'mean':mean},params['tilt']))


def restricted(obj,upper):
    """Cap only unprotected actions. Protected states can use the entire grid."""
    obj[:,:,0] = np.where(np.arange(obj.shape[1])[None,:]<=upper[:,None],obj[:,:,0],np.inf)
    return obj


def solve_cap(profile,params):
    week,mean = profile
    limits = [ceiling(w[1],m,params) for w,m in zip(week,mean)]
    price = penalties(params['price'],0.)
    value = np.zeros((len(GRID),30))
    delta = np.empty((DAYS,len(GRID),30))
    for i in reversed(range(DAYS)):
        day = (480+i)%7
        delta[i] = value[:,29:30]-value[:,PREV]
        obj = objectives(*week[day],value,price)
        value = restricted(obj,limits[day]).min(1)
        value -= value[:,:1]
    return delta


def actions(data,joint,delta,params):
    prob = data['prob']
    cap = ceiling(calibrated(data,params['method']),data['mean'],params)
    pen = penalties(params['price'],0.)
    tables = []
    for i in range(0,len(prob),DAYS):
        sl = slice(i,i+DAYS)
        obj = joint[sl]@delta[:len(prob[sl])]
        obj += data['loss'][sl,:,None]
        obj += prob[sl,:,None]*pen
        tables.append(restricted(obj,cap[sl]).argmin(1))
    return np.vstack(tables).astype(np.int16)


def run(folder,out):
    from v7.select import metrics
    from v7.bounds import hindsight
    from itertools import product
    samples,y,mse = [],[],[]
    for seed in V5['development']:
        with np.load(folder/f'dev{seed}.npz') as d:
            c = d['cash']
            samples.append(signals(d['log_size'],c))
            y.append(np.round(np.maximum(0,c[-240:,0]-c[-240:,1]),6))
            mse.append(d['mse'])
    mse = float(np.mean(mse))
    y = np.stack(y)
    data = {k:np.concatenate([a[k] for a in samples]) for k in samples[0]}
    _,joint = transition(data['x'],data['prob'],MODEL)
    week = profile()
    rows = []
    for price,cap,tilt in product((10,15,20,30,50,80,130,200,300,400,550,750,1200,1800),
                                 (.0125,.0175,.0225,.03,.04,.055),(-.3,.3,.8)):
        args = dict(price=price,cap=cap,tilt=tilt,method='state')
        delta = solve_cap(week,args)
        table = actions(data,joint,delta,args)
        stats = metrics(table,y,data['loss'],data['prob'])
        bound = float(np.mean([hindsight(a,b) for a,b in zip(y,table[:,0].reshape(y.shape))]))
        rows.append(dict(**args,**stats,bound=bound))
    safe = [r for r in rows if not r['failed'] and r['bound']<mse-.02]
    def best(budget):
        return min((r for r in safe if r['expected_repeats_4800']<=budget),
                   key=lambda r:(r['expected_relative_loss'],r['regret']))
    chosen = dict(INTEGRATED=best(.5),CAUTIOUS=best(.2),TRADE=best(1.5),
                  EDGE=min((r for r in rows if r['regret']<mse),key=lambda r:r['expected_repeats_4800']))
    out.mkdir(parents=True,exist_ok=True)
    with (out/'integrated.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    for name,r in chosen.items():
        print(name,r)
    (out/'second.json').write_text(json.dumps(dict(models=chosen,mse=mse,configurations=len(rows)),
                                    indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
