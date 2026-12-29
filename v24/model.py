"""Joint daily minimization on the full 0..65 grid. No fixed guard quantile."""
from functools import lru_cache
import json
import numpy as np
from v13.data import ROOT
from v21.model import encode
from v23.model import expected
from v23.forecast import inputs

BETAS = (0.,.06,.14,.24,.30,.36,.42)
PENALTIES = (800,4000,16000,50000,100000,180000,220000,260000,300000,340000,390000,450000,700000,1100000,1800000,3000000)
KNOTS = np.r_[0.,np.geomspace(.1,1e7,121)]
GRID = [dict(beta=b,penalty=l) for b in BETAS for l in PENALTIES]


def stage(loss,beta):
    return (1-beta)*loss[...,:66]+23*beta*loss[...,66:]


def envelope(p,loss):
    """Mean after minimizing, not an action chosen for the average day."""
    return np.array([(loss+price*p).min(axis=1).mean() for price in KNOTS])


def solve(stats,beta,penalty,horizon=240):
    """Backward induction; the curve approximates future values only."""
    T = np.asarray(stats['transition'])
    curves = np.asarray(stats['curves'][BETAS.index(beta)])
    value = np.zeros((len(T),30))
    prices = np.empty((horizon,len(T),30))
    previous = np.maximum(np.arange(30)-1,0)
    group = np.arange(len(T))[:,None]
    for t in reversed(range(horizon)):
        future = T@value
        stay = future[:,previous]
        price = future[:,29:]-stay
        price[:,1:] += penalty
        assert price.min()>=-1e-8 and price.max()<=KNOTS[-1]
        prices[t] = price = np.maximum(0,price)
        k = np.maximum(1,np.searchsorted(KNOTS,price))
        w = (price-KNOTS[k-1])/(KNOTS[k]-KNOTS[k-1])
        value = stay+curves[group,k-1]*(1-w)+curves[group,k]*w
    return prices


def action(law,stage_loss,price):
    """Evaluate all 66 actions. argmin breaks ties toward less capital."""
    return np.argmin(stage_loss+np.asarray(price)[...,None]*law,axis=-1)


def play(p,loss,g,y,table):
    """Replay paths in time order, using a close only after the decision."""
    steps = y.shape[-1]
    base = action(p,loss,table[np.arange(steps),g,0])
    n = np.zeros_like(base)
    reserve = base.copy()
    for t in range(steps):
        state = n[...,t]
        reserve[...,t] = action(p[...,t,:],loss[...,t,:],table[t,g[...,t],state])
        if t+1<steps:
            n[...,t+1] = np.where(y[...,t]>reserve[...,t],29,np.maximum(0,state-1))
    assert (reserve>=base).all()
    return base,reserve,n


@lru_cache(None)
def load():
    return json.loads((ROOT/'v24/results/frozen.json').read_text())


@lru_cache(None)
def controllers():
    f = load()
    return [(name,s['beta'],solve(f['stats'],**s)) for name,s in f['models'].items()]


def predict(d,y):
    from v23.model import predict as old
    from v23.direct import decision
    for row in old(d,y):
        if row[0] in ('V22','V22G','V23'):
            yield row
    yield decision(d,y)
    p,x = inputs(d)
    g,levels,point = encode(p,x)
    loss = expected(p)
    for name,beta,table in controllers():
        stage_loss = stage(loss,beta)
        if name=='V24':
            from v21.model import BASE
            yield 'LADDER',*ladder(p,stage_loss,g,y,table,levels[:,len(BASE):]),point
        yield name,*play(p,stage_loss,g,y,table),point


def ladder(p,loss,g,y,table,levels):
    """Matched ablation. Restrict protected actions only, retaining V24 prices."""
    base = action(p,loss,table[np.arange(len(y)),g,0])
    n = np.zeros_like(base)
    q = base.copy()
    for t in range(len(y)):
        if n[t]:
            options = np.maximum(base[t],levels[t,::-1])
            obj = loss[t,options]+p[t,options]*table[t,g[t],n[t]]
            q[t] = options[obj.argmin()]
        if t+1<len(y):
            n[t+1] = 29 if y[t]>q[t] else max(0,n[t]-1)
    return base,q,n
