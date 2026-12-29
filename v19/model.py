"""Historical protection premium, first-miss price and conditional guard floor."""
import json
import numpy as np
from v13.data import ROOT
from v18.model import context,floor,replay,policy as old_policy,load as old_load
from v19.forecast import inputs


def load():
    return json.loads((ROOT/'v19/results/frozen.json').read_text())


def trailing(v,prior,period=28):
    """Use only earlier days, restarting the history for each new path."""
    a = v.reshape(-1,240)
    total = np.column_stack((np.zeros(len(a)),a.cumsum(1)))
    i = np.arange(240)
    j = np.maximum(0,i-period)
    return ((total[:,i]-total[:,j]+prior*7)/(i-j+7)).ravel()


def features(p,x):
    ctx = context(p,x)
    # Approximate future incremental cost vs a reference base. Under a
    # constant first-miss hazard h, guard probability at lag j is (1-h)^(j-1).
    area = np.column_stack((np.zeros(len(p)),np.cumsum(.5*(p[:,1:]+p[:,:-1]),axis=1)))
    cost = np.arange(66)-12*area
    low = (cost+180*p).argmin(1)
    high = floor(p,np.full(len(p),1.8e-5))
    i = np.arange(len(p))
    premium = np.maximum(0,cost[i,high]-cost[i,low])
    hazard = trailing(p[i,low],.009)
    days = np.minimum(29,239-i%240)
    h = np.clip(hazard,1e-12,1-1e-12)
    duration = -np.expm1(days*np.log1p(-h))/h
    price = trailing(premium,7.5)*duration
    return cost,ctx,price,days


def base(p,f,mult,blend,weight,tilt):
    cost,ctx,price,days = f
    # The fixed component reproduces BEST when blend=0 and mult=1.
    fixed = 210*(days/29)*(1+.2*(1-days/29))
    activation = mult*(blend*price+(1-blend)*fixed)
    activation *= np.exp(tilt*ctx[:,5]-weight*ctx[:,0])
    return (cost+activation[:,None]*p).argmin(1)


def allowance(ctx,r):
    level,stress,cluster,uncertain,missing,width = ctx.T
    return r['tail']*np.exp(r['stress']*stress+r['cluster']*cluster+r['level']*level
                            -r['pad']*(uncertain+missing)+r['width']*width)


def policy(p,x,r,f=None):
    if f is None:
        f = features(p,x)
    low = base(p,f,*(r[k] for k in ('mult','blend','weight','tilt')))
    tau = allowance(f[1],r)
    return low,floor(p,tau),floor(p,tau*r['late']),tau


def predict(d,y,frozen):
    from v18.forecast import forecast as mixture
    p,x = inputs(d)
    prev,old_x = mixture(d)
    np.testing.assert_array_equal(x,old_x)
    legacy = old_load()['models']
    f = features(p,x)
    for name in ('V18','BEST','MOMENT','HYBRID',*frozen['models']):
        tail = prev if name in ('BEST','V18') else p
        if name in frozen['models']:
            r = frozen['models'][name]
            low,normal,late,tau = policy(p,x,r,f)
        else:
            r = legacy['BEST' if name=='HYBRID' else name]
            low,normal,late,tau = old_policy(tail,x,r)
        q,state = replay(y,low,normal,late)
        level = np.where(state>0,np.where(state<=5,late,normal),0)
        limit = np.where(state>0,tau*np.where(state<=5,r['late'],1.),0.)
        risk = np.where(state>0,tail[np.arange(len(q)),q],0.)
        yield name,low,q,(state,level,limit,risk)
