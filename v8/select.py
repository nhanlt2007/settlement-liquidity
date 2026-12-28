"""Screen quantile bands on the 25 development paths only."""
import csv
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np
from v6.select import V5
from v8.model import signals,calibrated,limits,bellman,plans

PRICES = (5,10,20,35,60,100,140,210,280,350,450,550,700)
BANDS = ((.12,.055),(.08,.035),(.06,.025),(.05,.0225),(.045,.02),(.04,.0175),(.035,.015),(.025,.01))
GUARDS = (.03,.02,.01,.005,.002,.001,.0005,.00035,.00025,.0001,.00005)
TILTS = (-.4,0.,.2,.4,.6,.8,1.)
METHODS = ('raw','global','state')


def evaluate(tables,band,y,data,prob):
    """Batch different floor/guard projections over the same paths."""
    lower,upper,safe = np.moveaxis(band,1,0)
    n,t = y.shape
    index = np.arange(n)*t
    base = np.clip(tables[:,0],lower,upper)
    upper_guard = np.maximum(base,safe)
    q = np.empty((len(lower),n,t),dtype=np.int16)
    active = np.empty_like(q,dtype=bool)
    d = np.zeros((len(lower),n),int)
    for j in range(t):
        i = index+j
        active[:,:,j] = d>0
        q[:,:,j] = np.where(d>0,np.maximum(tables[i,d],upper_guard[:,i]),base[:,i])
        d = np.where(q[:,:,j]<y[:,j],29,np.maximum(0,d-1))
    miss = q<y
    acc = np.cumsum(miss,axis=2)
    count = acc[:,:,29:].copy()
    count[:,:,1:] -= acc[:,:,:-30]
    q = q.reshape(len(lower),-1)
    idx = np.arange(y.size)
    oracle = np.minimum(np.ceil(y),np.floor(y)+12*(y%1)).ravel()
    assert y.max()<=65
    cost = q+12*np.maximum(0,y.ravel()-q)
    regret = (cost-oracle)/np.maximum(1,oracle)
    risk = np.maximum(prob[idx,q],data['prob'][idx,q])*active.reshape(q.shape)
    # Exact hindsight floor for q >= base. Evaluate each base independently
    # of the guard threshold. Choose non-overlapping rounding savings.
    up = np.maximum(np.ceil(y).ravel(),base)
    down = np.ceil(y).ravel()-1
    benefit = np.where(down>=base,(up-down-12*(y.ravel()-down))/np.maximum(1,oracle),0.)
    benefit = benefit.reshape(len(lower),n,t)
    dp = np.zeros((len(lower),n,t+1))
    for i in range(t):
        dp[:,:,i+1] = np.maximum(dp[:,:,i],dp[:,:,max(0,i-29)]+benefit[:,:,i])
    lower_bound = ((up-oracle)/np.maximum(1,oracle)).mean(1)-dp[:,:,-1].mean(1)/t
    return dict(bound=lower_bound,regret=regret.mean(1),base=base.mean(1),reserve=q.mean(1),
                misses=miss.sum((1,2)),failed=(count>=2).sum((1,2)),
                repeats=(active&miss).sum((1,2)),risk4800=risk.mean(1)*4800,
                relative_loss=data['loss'][idx,q].mean(1),
                lower_active=(tables[:,0]<lower).mean(1),upper_active=(tables[:,0]>upper).mean(1))


def run(folder,out):
    dev = []
    target = []
    baseline = []
    for seed in V5['development']:
        with np.load(folder/f'dev{seed}.npz') as d:
            cash = d['cash']
            dev.append(signals(d['log_size'],cash))
            target.append(np.round(np.maximum(0,cash[-240:,0]-cash[-240:,1]),6))
            baseline.append(d['mse'])
    mse = float(np.mean(baseline))
    y = np.stack(target)
    data = {k:np.concatenate([r[k] for r in dev]) for k in dev[0]}
    tables = plans(data,bellman(PRICES))
    records = []
    for method in METHODS:
        prob = calibrated(data,method)
        opts = [dict(method=method,floor=lo,cap=hi,guard=g,tilt=t)
                for (lo,hi),g,t in product(BANDS,GUARDS,TILTS)]
        ranges = np.array([limits(data,p,prob) for p in opts])
        for price,table in tables.items():
            for j in range(0,len(opts),24):
                results = evaluate(table,ranges[j:j+24],y,data,prob)
                for k,p in enumerate(opts[j:j+24]):
                    records.append(dict(price=price,**p,**{key:a[k].item() for key,a in results.items()}))
    out.mkdir(parents=True,exist_ok=True)
    with (out/'search.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    state = [r for r in records if r['method']=='state' and r['upper_active']>.01 and r['lower_active']>.01]
    safe = [r for r in state if not r['failed'] and r['bound']<mse]
    def best(rows):
        return min(rows,key=lambda r:(r['relative_loss'],r['regret']))
    print('MSE',mse,'safe',len(safe),'best risk',min(r['risk4800'] for r in safe),flush=True)
    chosen = {'V8':best([r for r in safe if r['risk4800']<=.30]),
              'STRICT':best([r for r in safe if r['risk4800']<=.1]),
              'BALANCED':best([r for r in safe if r['risk4800']<=1.]),
              'LOW_BASE':best([r for r in safe if r['risk4800']<=.30 and r['base']<=30.5]),
              'LEAN':best(safe),'COST':best(state)}
    chosen['NEAR'] = min((r for r in state if r['regret']<mse),key=lambda r:(r['risk4800'],r['regret']))
    chosen['MARGIN'] = min(state,key=lambda r:(max(0,r['regret']-mse)+.001*r['failed'],r['regret']))
    for name,r in chosen.items():
        print(name,r)
    (out/'frozen.json').write_text(json.dumps(dict(models=chosen,development=V5['development'],
        configurations=len(records),mse=mse),indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
