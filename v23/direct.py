"""One Bellman improvement using the actual conditional law of the current day."""
from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from v13.data import ROOT
from v21.model import GUARD,BASE
from v23.model import expected,load

# No penalty for a first miss. Its opportunity cost is the difference in
# continuation value between 29 protected days and immediate free operation.
@lru_cache(None)
def prices(beta,tau):
    data = load()['stats']
    c,r,p = (np.array(data[k]) for k in ('cost','regret','prob'))
    T = np.array(data['transition'])
    stage = (1-beta)*c+23*beta*r
    a = len(BASE)+GUARD.index(tau)
    value = np.zeros((24,30))
    result = np.zeros((240,24))
    for t in reversed(range(240)):
        future = T@value
        free = future[:,0]
        gap = future[:,29]-free
        result[t] = gap
        value[:,0] = free+(stage[:,:len(BASE)]+gap[:,None]*p[:,:len(BASE)]).min(1)
        value[:,1:] = (stage[:,a,None]+future[:,:29]+p[:,a,None]*
                        (25000+future[:,29:]-future[:,:29]))
    return result


def actions(p,g,beta,tau,scale,loss=None):
    loss = expected(p) if loss is None else loss
    day = np.arange(len(p))%240
    gap = prices(beta,tau)[day,g]
    obj = (1-beta)*loss[:,:66]+23*beta*loss[:,66:]+(scale*gap[:,None])*p
    guard = np.minimum((p>tau).sum(1),65)
    return np.minimum(obj.argmin(1),guard),guard


def play(y,base,guard):
    n = np.zeros_like(base)
    q = np.empty_like(base)
    for t in range(240):
        q[...,t] = np.where(n[...,t],guard[...,t],base[...,t])
        if t<239:
            n[...,t+1] = np.where(y[...,t]>q[...,t],29,np.maximum(0,n[...,t]-1))
    return q,n


@lru_cache(None)
def spec():
    return json.loads((ROOT/'v23/results/direct.json').read_text())


def decision(d,y):
    from v23.forecast import inputs
    from v21.model import encode
    p,x = inputs(d)
    group,_,point = encode(p,x)
    low,hi = actions(p,group,**spec())
    q,n = play(y,low,hi)
    return 'V23G',low,q,n,point
