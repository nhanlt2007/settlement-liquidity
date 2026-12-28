"""Development only. Frozen selection over forecast mixtures and base/guard actions."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v4.model import pool,select
from v4.select import DEV
from v5.forecast import fit,distribution,curves

SCENARIOS={'same':0.,'lag50':.50,'lag75':.75}
MIXES=(0.,.5,1.)
BASES=(1.,2.,3.,4.,5.,6.,7.,8.,9.,10.,11.,12.,14.,16.)
GUARDS=(30.,60.,100.,175.,250.,350.,500.,700.,1000.,1500.)
TILTS=(-.30,0.,.3,.6)
ROOT=Path(__file__).resolve().parents[1]


def schedule(cash,lag):
    """Retain the final receivable explicitly rather than moving it earlier."""
    c=cash.copy()
    c[:,1]*=1-lag
    c[1:,1]+=lag*cash[:-1,1]
    closing=float(lag*cash[-1,1])
    assert np.isclose(c[:,1].sum()+closing,cash[:,1].sum(),rtol=1e-12)
    return c,closing


def forecast_data(dev,pars,lag,mix):
    forecasts=[distribution(x,pars,mix,c[:,1],lag) for x,c in dev]
    arg=[np.concatenate([f[k][-240:] for f in forecasts]) for k in range(3)]
    return curves(*arg,forecasts[0][3])


def actions(L,P,mean,params):
    z=np.clip((mean-19)/6,-2,2)
    base=select(L,P,params['base']*np.exp(z*params['tilt']))
    guard=select(L,P,params['guard'])
    return base,np.maximum(base,guard)


def scores(y,base,guard,oracle,prob):
    r=np.zeros_like(y)
    prev=np.full(len(y),-30)
    protected=np.zeros_like(y,dtype=bool)
    for i in range(y.shape[1]):
        protected[:,i]=i-prev<30
        r[:,i]=np.where(protected[:,i],guard[:,i],base[:,i])
        prev=np.where(y[:,i]>r[:,i],i,prev)
    miss=r<y
    counts=np.lib.stride_tricks.sliding_window_view(miss,30,axis=1).sum(2)
    amount=r+12*np.maximum(0,y-r)
    avg=lambda a:float(np.mean(a))
    return dict(regret=avg((amount-oracle)/np.maximum(oracle,1)),cost=avg(amount),
        base_mean=avg(base),reserve_mean=avg(r),floor=avg(np.maximum(0,base-oracle)/np.maximum(1,oracle)),
        misses=int(miss.sum()),failed=int((counts>=2).sum()),worst=int(counts.max()),
        risk_proxy=avg(prob*protected)*2400)


def search(data,out):
    dev=[]
    for seed in DEV:
        with np.load(data/f"dev{seed}.npz") as d:
            dev.append((d['log_size'],d['cash']))
    pars={'filter':fit(dev),'linear':pool(dev)}
    old=json.loads((ROOT/'v4/results/frozen.json').read_text())
    assert np.allclose(pars['linear']['income'],old['prior']['income'])
    records=[]
    chosen={}
    forecasts=[]
    for name,lag in SCENARIOS.items():
        cash=np.stack([schedule(c,lag)[0][-240:] for _,c in dev])
        y=np.maximum(0,cash[:,:,0]-cash[:,:,1])
        opt=np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
        for mix in MIXES:
            print(name,mix,flush=True)
            loss,P,mean=forecast_data(dev,pars,lag,mix)
            rmse=float(np.sqrt(np.mean((y.ravel()-mean)**2)))
            forecasts.append(dict(scenario=name,mix=mix,rmse=rmse,
                mae=float(np.abs(y.ravel()-mean).mean()),bias=float((mean-y.ravel()).mean())))
            guards={h:select(loss,P,h) for h in GUARDS}
            for b in BASES:
                for tilt in TILTS:
                    base=select(loss,P,b*np.exp(tilt*np.clip((mean-19)/6,-2,2)))
                    for h,q in guards.items():
                        guard=np.maximum(base,q)
                        prob=P[np.arange(y.size),guard].reshape(y.shape)
                        metrics=scores(y,base.reshape(y.shape),guard.reshape(y.shape),opt,prob)
                        records.append(dict(scenario=name,mix=mix,base=b,tilt=tilt,guard=h,
                            rmse=rmse,**metrics))
        rows=[r for r in records if r['scenario']==name]
        # Keep the filter in the primary comparison, and reject any model
        # more than 0.5% above the best forecasting RMSE.
        near=[r for r in rows if r["mix"]>0 and r['rmse']<=min(x['rmse'] for x in rows)*1.005]
        if name=='same':
            near=[r for r in near if r['base_mean']<31.8 and r['floor']<old['dev_mse']]
        def best(pool):
            return min(pool,key=lambda r:(r['regret'],r['base_mean']))
        chosen[name]={
            'V5':best([r for r in near if r['failed']==0 and r['risk_proxy']<=.20]),
            'LEAN':best([r for r in near if r['failed']==0]),
            'COST':best(near),
        }
        print(chosen[name],flush=True)
    out.mkdir(parents=True,exist_ok=True)
    for filename,items in [('search',records),('forecasts',forecasts)]:
        with (out/(filename+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,list(items[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(items)
    (out/'frozen.json').write_text(json.dumps(dict(development=DEV,models=chosen,parameters=pars,
        configurations=len(records)),indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    search(Path(sys.argv[1]),Path(sys.argv[2]))
