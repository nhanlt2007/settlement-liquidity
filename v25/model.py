"""Keep LEAN's free action as anchor and the 17 V24 LADDER protection levels."""
from functools import lru_cache
import json
import numpy as np
from v13.data import ROOT
from v21.model import encode,BASE,GUARD,simulate
from v23.model import expected,controllers as previous,options as previous_options
from v23.forecast import inputs
from v23.direct import play
from v24.model import solve,stage,action,load as old,play as original
from v25.forecast import adjust
from v25.signals import GROUPS,context

ABLATIONS = {'NO_REL':'reliability','NO_ORDER':'order','NO_OUTLAY':'outlay'}


@lru_cache(None)
def lean():
    data = old()
    params = data['models']['LEAN']
    return params['beta'],solve(data['stats'],**params)


@lru_cache(None)
def load():
    return json.loads((ROOT/'v25/results/frozen.json').read_text())


def anchor(p,x):
    beta,table = lean()
    shape = p.shape[:-1]
    flat = p.reshape(-1,66)
    g,levels,point = encode(flat,x.reshape(-1,4))
    loss = stage(expected(flat),beta)
    day = np.arange(len(g))%240
    base = action(flat,loss,table[day,g,0])
    ladder = levels[:,len(BASE):][:,::-1].astype(int)
    assert ladder.shape==(len(g),17)
    return (base.reshape(shape),ladder.reshape(*shape,17),g.reshape(shape),
            loss.reshape(*shape,66),point.reshape(shape))


def score(z,fit,omit=None):
    # Relative to the training mean, clipping prevents one group from
    # compensating for a complete loss of either confirmation stream.
    a = z.copy()
    if omit is not None:
        i = GROUPS.index(omit)
        a[...,i] = fit['mean'][i]
    return np.cbrt(a.prod(axis=-1))


def at(p,q):
    return np.take_along_axis(p,q[...,None],axis=-1)[...,0]


def plans(anchor_q,levels,law,quality,free,guard,gate,cut):
    """Only raise capital if the current candidate exceeds its risk limit."""
    good = quality>=gate
    candidate = np.maximum(0,anchor_q-np.where(good,cut,0))
    # If a proposed cut fails the test, keep as much of the cut as is feasible.
    floor = np.minimum(65,(law>free).sum(-1))
    base = np.maximum(candidate,floor)
    # Ordinary and early-confirmed days have different repeat-risk caps.
    cap = np.where(good,guard,min(guard,6e-6))
    required = np.minimum(65,(law>cap[...,None]).sum(-1))
    k = np.minimum(16,(levels<required[...,None]).sum(-1))
    high = np.maximum(base,at(levels,k))
    high = np.where(at(law,base)>cap,high,base)
    return base,high,good,cap


def signals_policy(p,z,baseline,levels,y,fit,spec,omit=None):
    law = adjust(p,z,fit,omit)
    base,high,good,cap = plans(baseline,levels,law,score(z,fit,omit),**spec)
    q,n = play(y,base,high)
    return base,q,n,law,good,cap


def legacy(p,x,y):
    """Original locked V23 and V24 LEAN on identical observations."""
    g,levels,point = previous_options(p,x)
    table = previous()[:1]
    t = np.arange(len(y))
    seq = list(simulate(y[None],g,levels,table))
    yield 'V23',levels[t,table[0,t,g,0]],np.array([q[0,0] for _,q,_ in seq]),np.array(
        [n[0,0] for _,_,n in seq]),point
    beta,prices = lean()
    yield 'V24_LEAN',*original(p,stage(expected(p),beta),g,y,prices),point


def predict(d,y,z):
    p,x = inputs(d)
    yield from legacy(p,x,y)
    baseline,levels,_,_,point = anchor(p,x)
    f = load()
    for name,spec in f['models'].items():
        base,q,n,_,_,_ = signals_policy(p,z,baseline,levels,y,f['fit'],spec,ABLATIONS.get(name))
        # Probability calibration targets exceedances only. Retain the
        # unmodified V23 point forecast for a like-for-like MAE comparison.
        yield name,base,q,n,point
