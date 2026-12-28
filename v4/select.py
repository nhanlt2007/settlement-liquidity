"""Pre-test search over conditional and dynamic guard policies."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v4.model import pool, curves, bellman, select, band

DEV=[*range(41001,41006),*range(42001,42006),*range(43001,43006),*range(44001,44011)]
WEIGHTS=[0.,.15,.35,.6]
GUARD=[20,30,45,60,85,120,175,250,350,500,750,1100]
BASE=[2,4,6,8,10,12,14,16,18,20,23,27]
SHAPES=[-.45,-.2,0.,.2,.45]


def evaluate(y,oracle,actions,survival):
    n=len(y)
    remaining=np.zeros(n,int)
    reserve=np.zeros_like(y)
    active=np.zeros_like(y,bool)
    idx=np.arange(n)
    for t in range(y.shape[1]):
        active[:,t]=remaining>0
        q=actions[idx,t,band(remaining)]
        reserve[:,t]=q
        remaining=np.where(q<y[:,t],29,np.maximum(0,remaining-1))
    hits=y>reserve
    counts=np.lib.stride_tricks.sliding_window_view(hits,30,axis=1).sum(2)
    cost=reserve+12*np.maximum(y-reserve,0)
    regret=(cost-oracle)/np.maximum(1,oracle)
    extra=reserve-actions[:,:,0]
    prob=np.take_along_axis(survival,reserve.astype(int)[:,:,None],axis=2)[:,:,0]
    return dict(regret=float(regret.mean()),cost=float(cost.mean()),days=int(active.sum()),
        premium=float(extra.mean()),premium_active=float(extra[active].mean()) if active.any() else 0.,
        misses=int(hits.sum()),failed=int((counts>=2).sum()),worst=int(counts.max()),
        expected_repeats_2400=float((prob*active).mean()*2400))


def options(loss,survival):
    for g in GUARD:
        for shape in SHAPES:
            prices=[float(g*np.exp(shape*(i-2)/2)) for i in range(5)]
            for b in BASE:
                if b<min(prices):
                    yield dict(family="flat" if shape==0 else "taper" if shape>0 else "restart",
                               base=b,guard=g,shape=shape,prices=[b]+prices)
    for g in GUARD:
        prices=bellman(loss,survival,g)
        yield dict(family="dynamic",base=prices[0],guard=g,shape=0.,prices=prices)


def search(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    dev=[]
    for seed in DEV:
        with np.load(folder/f"dev{seed}.npz") as data:
            dev.append((data["log_size"],data["cash"],data["point"],data["mse"]))
    prior=pool([(d[0],d[1]) for d in dev])
    y=np.stack([np.maximum(0,cash[-240:,0]-cash[-240:,1]) for _,cash,_,_ in dev])
    oracle=np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
    mse=float(np.mean([d[3] for d in dev]))
    records=[]
    for w in WEIGHTS:
        print('weight',w,flush=True)
        loss,prob=(np.concatenate(a) for a in zip(*(curves(s,p,prior,w) for s,_,p,_ in dev)))
        cache={}
        def action(price):
            if price not in cache:
                cache[price]=select(loss,prob,price).reshape(y.shape)
            return cache[price]
        for params in options(loss,prob):
            table=np.stack([action(z) for z in params["prices"]],axis=-1)
            metrics=evaluate(y,oracle,table,prob.reshape(*y.shape,66))
            records.append(dict(weight=w,**params,**metrics))
    with (out/"search.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    def best(rule):
        return min((r for r in records if rule(r)),key=lambda r:r['regret'])
    models=dict(
        V4=best(lambda r:r["failed"]==0 and r["expected_repeats_2400"]<=.20 and r["weight"]>0),
        ADAPT=best(lambda r:r["failed"]==0 and r["family"] in ("taper","restart") and r["weight"]>0),
        DP=best(lambda r:r["failed"]==0 and r["family"]=="dynamic" and r["weight"]>0),
        LOW=best(lambda r:r["regret"]<mse and r["weight"]>0 and r["failed"]==min_fail(records,mse)),
        MIN=best(lambda r:r["weight"]>0))
    frozen=dict(dev_seeds=DEV,dev_mse=mse,prior=prior,models=models,configurations=len(records))
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')
    print(mse,len(records))
    for key,r in models.items():
        print(key,r)


def min_fail(records,mse):
    return min(r['failed'] for r in records if r['weight']>0 and r['regret']<mse)


if __name__=='__main__':
    search(Path(sys.argv[1]),Path(sys.argv[2]))
