"""Bellman policy over conditional cost-minimizing reserves and tail floors."""
from functools import lru_cache
import json
import numpy as np
from v13.data import ROOT
from v21.model import BASE,GUARD,encode as quantiles,simulate
from v22.guard import guarded
from v22.model import constrain,decide
from v23.forecast import inputs

PRICES = (0,10,25,45,65,85,105,125,145,165,185,210,240,280,340,420)
assert len(PRICES)==len(BASE)


@lru_cache(None)
def losses():
    y = np.r_[0.,np.arange(65)+.5,66.][:,None]
    q = np.arange(66)
    cost = q+12*np.maximum(0,y-q)
    oracle = cost.min(1,keepdims=True)
    return np.column_stack((cost,(cost-oracle)/np.maximum(1,oracle)))


def expected(p):
    mass = -np.diff(p,axis=1,prepend=1.,append=0.)
    return mass@losses()


def options(p,x):
    group,q,point = quantiles(p,x)
    # Keep base no higher than the smallest guard. Each price models a
    # distinct future holding cost triggered by an uncovered day.
    for i in range(0,len(p),4096):
        sl = slice(i,i+4096)
        cost = expected(p[sl])[:,:66]
        for a,price in enumerate(PRICES):
            q[sl,a] = np.minimum(q[sl,-1],(cost+price*p[sl]).argmin(1))
    return group,q,point


@lru_cache(None)
def load():
    return json.loads((ROOT/'v23/results/frozen.json').read_text())


@lru_cache(None)
def controllers():
    f = load()
    return np.stack([constrain(f['stats'],r) for r in f['models'].values()])


def predict(d,y):
    yield from guarded(d,y)
    p,x = inputs(d)
    # Only the forecast changes in MIX. Reuse the unmodified V22 action map.
    from v22.model import controllers as old
    yield 'MIX',*next(decide(p,x,y,old()[:1]))
    group,q,point = options(p,x)
    tables = controllers()
    path = list(simulate(y[None],group,q,tables))
    t = np.arange(len(y))
    for k,name in enumerate(load()['models']):
        base = q[t,tables[k,t,group,0]]
        yield name,base,np.array([a[0,k] for _,a,_ in path]),np.array([n[0,k] for _,_,n in path]),point
