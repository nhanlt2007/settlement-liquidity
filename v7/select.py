"""Development-only selection of the repeat price and horizon."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from v6.select import V5
from v7.dp import forecast,estimate,kernel,transition,solve,action_table,replay,curves

PRICES = (5,10,15,20,30,45,60,85,120,160,220,300,400,550,750,1000,1500,2200,3500)
SHAPES = (0.,.5,1.)
PADDING = (0,35)


def metrics(table,y,loss,prob):
    q,state = np.array([r for i,path in enumerate(y)
                        for r in replay(table[i*240:(i+1)*240],path)]).T
    idx = np.arange(y.size)
    miss = y.ravel()>q
    counts = np.lib.stride_tricks.sliding_window_view(miss.reshape(y.shape),30,axis=1).sum(2)
    oracle = np.minimum(np.ceil(y),np.floor(y)+12*(y%1)).ravel()
    assert y.max()<=65
    cost = q+12*np.maximum(0,y.ravel()-q)
    return dict(regret=float(((cost-oracle)/np.maximum(1,oracle)).mean()),
                base=float(table[:,0].mean()),reserve=float(q.mean()),misses=int(miss.sum()),
                failed=int((counts>=2).sum()),repeats=int((miss & (state>0)).sum()),
                expected_repeats_4800=float(np.mean(prob[idx,q]*(state>0))*4800),
                expected_relative_loss=float(loss[idx,q].mean()))


def run(folder,out):
    data = []
    baseline = []
    for seed in V5['development']:
        with np.load(folder/f'dev{seed}.npz') as d:
            baseline.append(d['mse'])
            data.append((d['log_size'],d['cash']))
    mse = float(np.mean(baseline))
    prior = V5['parameters']
    model = estimate(data,prior)
    week = kernel(prior,model)
    forecasts = [forecast(size,prior) for size,_ in data]
    x,a,b,c = [np.concatenate([f[k][-240:] for f in forecasts]) for k in range(4)]
    loss,prob,_ = curves(a,b,c,forecasts[0][-1])
    _,joint = transition(x,prob,model)
    y = np.round(np.stack([np.maximum(0,c[-240:,0]-c[-240:,1]) for _,c in data]),6)
    records = []
    for pad in PADDING:
        for shape in SHAPES:
            print(pad,shape,flush=True)
            for price in PRICES:
                v = solve(week,price,shape,pad)
                table = action_table(loss,prob,joint,v,price,shape)
                records.append(dict(price=price,shape=shape,padding=pad,**metrics(table,y,loss,prob)))
    out.mkdir(parents=True,exist_ok=True)
    with (out/'search.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    def best(pool):
        return min(pool,key=lambda r:(r['expected_relative_loss'],r['regret']))
    safe = [r for r in records if not r['failed']]
    chosen = {'V7':best([r for r in safe if r['expected_repeats_4800']<=.30]),
              'STRICT':best([r for r in safe if r['expected_repeats_4800']<=.08]),
              'BALANCED':best([r for r in safe if r['expected_repeats_4800']<=1]),
              'LEAN':best(safe),'COST':best(records)}
    chosen['NEAR'] = min((r for r in records if r['regret']<mse),
                         key=lambda r:(r['expected_repeats_4800'],r['regret']))
    for name,r in chosen.items():
        print(name,r)
    (out/'frozen.json').write_text(json.dumps(dict(transition=model,models=chosen,
        mse=mse,development=V5['development'],configurations=len(records)),indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
