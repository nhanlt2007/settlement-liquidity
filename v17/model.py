"""Finite-horizon risk inventory for the 29 days following a shortage."""
from functools import lru_cache
import json
import numpy as np
from v13.data import ROOT
from v15.model import base,objectives
from v16.model import forecast,inputs,regime,plan,load as legacy

UNITS = 87
SPEND = np.arange(1,10)
LEVELS = (.001,.00025,.00008)


def load():
    return json.loads((ROOT/'v17/results/frozen.json').read_text())


def strata(ctx):
    severe,uncertain,offline,group = ctx.T
    return np.select([offline>.5,group>=.5,uncertain>.5,severe>.5],[4,3,2,1],0)


def calibrate(p,y,ctx):
    # Fit multiplicative tail correction on the discrete action actually
    # implied by each threshold. Shrink towards the pooled observed/expected ratio.
    bucket = strata(ctx)
    rows,adjust = [],[]
    for threshold in LEVELS:
        q = np.minimum(65,(p>threshold).sum(1))
        risk = p[np.arange(len(p)),q]
        hit = y>q
        pooled = (hit.sum()+10)/(risk.sum()+10)
        factors = []
        for i in range(5):
            take = bucket==i
            observed = int(hit[take].sum())
            expected = float(risk[take].sum())
            factor = (observed+6*pooled)/(expected+6)
            factors.append(factor)
            rows.append(dict(threshold=threshold,stratum=i,days=int(take.sum()),
                             observed=observed,expected=expected,factor=factor))
        adjust.append(factors)
    return np.clip(np.exp(np.mean(np.log(adjust),axis=0)),.65,3.),rows


@lru_cache(None)
def bellman(tilt):
    """Approximate future holding premium with log-tail slopes and grid rounding."""
    # Only differences between actions matter. Integrate rounding offset and
    # marginal cost under a discrete prior, independent of the test series.
    slope,offset,level = np.meshgrid([.85,1.1,1.35,1.6],np.arange(10)/10,[.45,1.,1.55])
    gain = np.floor(slope.ravel()[:,None]*np.log(SPEND)+offset.ravel()[:,None])
    cost = -gain*(1+tilt*(level.ravel()[:,None]-1))
    value = np.full((30,UNITS+1),np.inf)
    value[0] = 0.
    for days in range(1,30):
        budgets = np.arange(days,UNITS+1)
        after = budgets[:,None]-SPEND
        future = np.where(after>=0,value[days-1,after],np.inf)
        value[days,budgets] = (cost[:,None,:]+future).min(2).mean(0)
    return value


def options(p,mean,ctx,scale,r):
    # For each permitted debit choose the smallest integer q that covers
    # its calibrated tail. Cap saturation is logged, never silently dropped.
    correction = np.asarray(scale)[strata(ctx)]**r['cal']
    severity,uncertainty,offline,group = ctx.T
    correction *= np.exp(r['pad']*np.maximum(group,uncertainty)-r['stress']*severity)
    adjusted = p*correction[:,None]
    unit = r['budget']/UNITS
    choices = np.empty((len(p),len(SPEND)),np.int16)
    for j,a in enumerate(SPEND):
        choices[:,j] = np.minimum(65,(adjusted>unit*a).sum(1))
    weight = 1+r['tilt']*np.clip((20-mean)/16,-.55,.55)
    return choices,weight,adjusted


def step(choices,weight,remaining,budget,tilt,cap=0,floor=None):
    after = budget[:,None]-SPEND
    future = bellman(tilt)[remaining[:,None]-1,np.maximum(after,0)]
    scores = np.where(after>=remaining[:,None]-1,choices*weight[:,None]+future,np.inf)
    # Avoid exhausting leftover risk in the last part of a protection period.
    if cap:
        scores = np.where((remaining[:,None]<=cap)&(SPEND>1),np.inf,scores)
    best = scores.argmin(1)
    q = choices[np.arange(len(best)),best]
    if floor is not None:
        q = np.maximum(q,np.where(remaining<=cap,floor[:,1],floor[:,0]))
    return q,SPEND[best]


def safety_floor(p,r):
    if not r.get('ceiling',0):
        return None
    # Keep a second limit on the original V16 survival curve even when
    # the model-adjusted risk is small. All decisions stay on the same grid.
    return np.minimum(65,np.column_stack([(p>z).sum(1) for z in (r['ceiling'],r.get('late',1e-5))]))


def simulate(y,low,choices,weight,tilt,cap=0,floor=None):
    # Time advances across all paths at once. Only today's outcome updates state.
    n,t = y.shape
    q = low.reshape(n,t).copy()
    state = np.zeros((n,t),np.int16)
    bank = np.zeros_like(state)
    debit = np.zeros_like(state)
    for i in range(t):
        idx = np.flatnonzero(state[:,i])
        if len(idx):
            date = idx*t+i
            chosen,spent = step(choices[date],weight[date],state[idx,i],bank[idx,i],tilt,cap,
                                 None if floor is None else floor[date])
            q[idx,i] = np.maximum(q[idx,i],chosen)
            debit[idx,i] = spent
        if i+1<t:
            miss = y[:,i]>q[:,i]
            state[:,i+1] = np.where(miss,29,np.maximum(0,state[:,i]-1))
            bank[:,i+1] = np.where(miss,UNITS,np.where(state[:,i]>1,bank[:,i]-debit[:,i],0))
    return q,state,bank,debit


def inputs_for(d):
    pars,ctx = forecast(d)
    return inputs(pars),np.column_stack((ctx,regime(d)[2][-240:]))


def predict(d,y,frozen):
    values,ctx = inputs_for(d)
    p,mean = values[1:3]
    old = legacy()['models']['V16']
    v16 = plan(values,ctx[:,:3],old)[0]
    floor = np.minimum(65,(p>8e-5).sum(1))
    v16g = v16.copy()
    mask = ctx[:,3]>=.5
    v16g[mask,1:] = np.maximum(v16g[mask,1:],floor[mask,None])
    from v7.dp import replay
    for name,table in [('V16',v16),('V16G',v16g)]:
        yield name,table[:,0],np.array([q for q,_ in replay(table,y)]),None
    obj = objectives(values)
    for name,r in frozen['models'].items():
        low = base(obj,p,r['alpha'],r['price'],.55)
        choices,weight,adj = options(p,mean,ctx,frozen['scale'],r)
        q,state,bank,debit = simulate(y[None,:],low,choices,weight,r['tilt'],r['cap'],safety_floor(p,r))
        assigned = adj[np.arange(len(q[0])),q[0]]
        yield name,low,q[0],(state[0],bank[0],debit[0],assigned)
