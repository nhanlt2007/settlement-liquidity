"""Search using development paths only. Batch across policy variants and seeds."""
import csv
import itertools
import json
from pathlib import Path
import sys
import numpy as np
from v5.select import forecast_data, ROOT
from v6.model import signals, base_action, guards, reference

V5 = json.loads((ROOT/'v5/results/frozen.json').read_text())
OLD = V5['models']['same']['V5']
BASES = [(b,t) for b in (5,7,9,11,13,16) for t in (-.3,0.,.3)]
PRICES = (25,40,60,85,110,140,180,220,280,360,450,500,650,850)
DISCOUNTS = (0.,.35,.7,1.,1.5,2.,3.)
SLOPES = (-.6,-.3,0.,.3,.6)


def replay(y, loss, prob, base, high, reference_q):
    """Same rolling decisions as v4.model.apply, batched over multiple plans."""
    n = y.size
    seeds, days = y.shape
    m = len(base)
    rem = np.zeros((m,seeds),int)
    q = np.empty((m,seeds,days),dtype=np.int16)
    protected = np.empty_like(q,dtype=bool)
    idx = np.arange(m)[:,None]
    origin = np.arange(seeds)*days
    for i in range(days):
        t = origin+i
        protected[:,:,i] = rem>0
        guard = high[idx,t,np.maximum(0,(rem-1)//6)]
        b = base[:,t]
        q[:,:,i] = np.where(rem>0,np.maximum(b,guard),b)
        rem = np.where(y[:,i]>q[:,:,i],29,np.maximum(0,rem-1))
    miss = q<y
    acc = np.cumsum(miss,axis=2)
    windows = acc[:,:,29:].copy()
    windows[:,:,1:] -= acc[:,:,:-30]
    q = q.reshape(m,n)
    row = np.arange(n)
    cost = q+12*np.maximum(0,y.ravel()-q)
    opt = np.minimum(np.ceil(y),np.floor(y)+12*(y%1)).ravel()
    assert y.max()<=65
    actual = (cost-opt)/np.maximum(1,opt)
    risk = prob[row,q]*protected.reshape(m,n)
    delta = loss[row,q]-loss[row,reference_q]
    return dict(regret=actual.mean(1),cost=cost.mean(1),reserve=q.mean(1),
                extra=(q-base).mean(1),failed=(windows>1).sum((1,2)),
                repeats_2400=risk.mean(1)*2400,expected_delta=delta.mean(1))


def run(folder,out):
    from v4.model import apply
    dev = []
    for seed in V5['development']:
        with np.load(folder/f'dev{seed}.npz') as data:
            dev.append((data['log_size'],data['cash']))
    y = np.round(np.stack([np.maximum(0,c[-240:,0]-c[-240:,1]) for _,c in dev]),6)
    loss,prob,mean = forecast_data(dev,V5['parameters'],0.,OLD['mix'])
    ref = reference(loss,prob,mean,OLD)
    q = np.array([a for i,path in enumerate(y) for a,_,_ in apply(ref[i*240:(i+1)*240],path)])
    z,low = signals(prob,mean)
    base = np.stack([base_action(loss,prob,z,b,t) for b,t in BASES]).astype(np.int16)
    options = list(itertools.product(PRICES,DISCOUNTS,SLOPES))
    results = []
    for start in range(0,len(options),5):
        opts = options[start:start+5]
        high = np.array([guards(loss,prob,low,*p) for p in opts],dtype=np.int16)
        values = replay(y,loss,prob,np.tile(base,(len(opts),1)),np.repeat(high,len(BASES),0),q)
        for i,((price,discount,slope),(b,t)) in enumerate(itertools.product(opts,BASES)):
            results.append(dict(base=b,tilt=t,price=price,discount=discount,slope=slope,
                                **{k:v[i].item() for k,v in values.items()}))
    def pick(rows):
        return min(rows,key=lambda r:(r['expected_delta'],r['regret']))
    same = [r for r in results if (r['base'],r['tilt'])==(OLD['base'],OLD['tilt'])]
    safe = [r for r in same if not r['failed']]
    chosen = {
        'V6':pick([r for r in safe if r['discount'] and r['repeats_2400']<=.50]),
        'FLAT':pick([r for r in safe if not r['discount'] and not r['slope'] and r['repeats_2400']<=.50]),
        'STRICT':pick([r for r in safe if r['discount'] and r['repeats_2400']<=.20]),
        'LEAN':pick([r for r in safe if r['discount']]),
        'JOINT':pick([r for r in results if (r['base'],r['tilt'])!=(OLD['base'],OLD['tilt']) and r['discount'] and not r['failed'] and r['repeats_2400']<=.50]),
        'COST':pick(results),
    }
    out.mkdir(exist_ok=True,parents=True)
    with (out/'search.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,list(results[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(results)
    (out/'frozen.json').write_text(json.dumps(dict(models=chosen,configurations=len(results),
        development=V5['development']),indent=2,allow_nan=False)+'\n')
    for name,r in chosen.items():
        print(name,*[round(v,5) for v in r.values()])


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
