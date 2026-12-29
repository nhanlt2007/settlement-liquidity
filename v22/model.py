"""Tail recalibration and Bellman control. No seed or scenario input."""
from functools import lru_cache
import json
import numpy as np
from v13.data import ROOT
from v19.forecast import inputs
from v21.model import encode, bellman, simulate, predict as previous, GUARD

PIVOT = .05
LEVELS = (.02,.01,.005,.002,.001,.0003,.0001,.00003,.00001)
GROUP = ('stable','noisy','cluster','transition','delayed','offline')


def risk_group(x):
    stress,cluster,shock,missing = x.T
    # Distinguish clustered cancellations even on a day without messages.
    return np.select([cluster>.5,missing==1,shock>.1,stress>.5,missing>=.33],
                     [2,5,3,1,4],0)


def adjust(p,x,slopes):
    """Continuous monotone map with a fixed join, preserving zeros and the body."""
    scale = np.asarray(slopes)[risk_group(x),None]
    return np.where(p<PIVOT,PIVOT*(p/PIVOT)**(1-scale),p)


def probes(p,y):
    """Fixed raw thresholds for comparing the same binary events across models."""
    q = np.column_stack([np.minimum(65,(p>level).sum(1)) for level in LEVELS])
    return q,np.take_along_axis(p,q,axis=1),y.reshape(-1,1)>q


def initial_limits(spec):
    # A small allowance for easy groups, a tighter cap in uncertain conditions.
    cap = np.full((24,3),GUARD.index(spec['cap']))
    cap[np.isin(np.arange(24)//4,[3,5])] = min(GUARD.index(9e-6),GUARD.index(spec['cap']))
    if spec['late']:
        cap[:,0] = np.maximum(0,cap[:,0]-spec['late'])
    return cap


def constrain(stats,spec):
    cap = spec.get('limits',initial_limits(spec))
    return bellman(stats,spec['beta'],spec['penalty'],limits=cap)[0]


@lru_cache(None)
def load():
    return json.loads((ROOT/'v22/results/frozen.json').read_text())


@lru_cache(None)
def controllers():
    f = load()
    return np.stack([constrain(f['stats'],r) for r in f['models'].values()])


def decide(p,x,y,tables):
    g,opt,point = encode(p,x)
    days = np.arange(len(g))
    path = list(simulate(y[None],g,opt,tables))
    for k,table in enumerate(tables):
        low = opt[days,table[days,g,0]]
        yield low,np.array([q[0,k] for _,q,_ in path]),np.array([n[0,k] for _,_,n in path]),point


def predict(d,y):
    for row in previous(d,y):
        if row[0] in ('V20','V21','ECON'):
            yield row
    p,x = inputs(d)
    fixed = adjust(p,x,load()['slopes'])
    tables = controllers()
    # Factorial ablations: change only probabilities, then only the control rule.
    from v21.model import controllers as old
    yield 'TAIL',*next(decide(fixed,x,y,old()[:1]))
    yield 'CONTROL',*next(decide(p,x,y,tables[:1]))
    for name,row in zip(load()['models'],decide(fixed,x,y,tables),strict=True):
        yield name,*row
