"""Cost of the first miss and the conditional safety floor are separate."""
import json
import numpy as np
from v13.data import ROOT
from v18.forecast import forecast,GRID


def load():
    return json.loads((ROOT/'v18/results/frozen.json').read_text())


def context(p,x):
    stress,cluster,shock,missing = x.T
    mean = np.trapezoid(p,axis=1)
    width = (p>.1).sum(1)-(p>.9).sum(1)
    level = np.clip((20-mean)/13,-1,1)
    uncertainty = 4*shock*(1-shock)
    return np.column_stack((level,stress,cluster,uncertainty,missing,(width-14)/5))


def base(p,ctx,price,tilt,end,weight):
    # Expected shortage cost (up to a constant) and price of triggering a guard.
    horizon = np.minimum(29,239-np.arange(len(p))%240)/29
    time = horizon*(1+end*(1-horizon))
    price_day = price*np.exp(tilt*ctx[:,5]-weight*ctx[:,0])
    area = np.cumsum((p[:,1:]+p[:,:-1])*.5,axis=1)
    score = GRID+12*(-np.column_stack((np.zeros(len(p)),area)))+(price_day*time)[:,None]*p
    return score.argmin(1)


def allowance(ctx,r):
    level,stress,cluster,uncertainty,missing,width = ctx.T
    # Model tail threshold, not a guarantee of realized coverage.
    return r['tail']*np.exp(r['stress']*stress+r['cluster']*cluster+r['level']*level
                            -r['pad']*(uncertainty+missing))


def floor(p,tau):
    return np.minimum(65,(p>tau[:,None]).sum(1))


def policy(p,x,r):
    ctx = context(p,x)
    low = base(p,ctx,r['price'],r['tilt'],r['end'],r['weight'])
    tau = allowance(ctx,r)
    normal = floor(p,tau)
    late = floor(p,tau*r['late'])
    return low,normal,late,tau


def replay(y,low,normal,late):
    last = -30
    q = low.copy()
    state = np.zeros(len(y),int)
    for t in range(len(y)):
        n = max(0,last+30-t)
        state[t] = n
        if n:
            q[t] = max(low[t],late[t] if n<=5 else normal[t])
        if q[t]<y[t]:
            last = t
    return q,state


def predict(d,y,frozen):
    from v17.model import predict as previous,load as legacy,inputs_for
    # Reproduce the archived policy, restricted to the V17 primary.
    old = legacy()
    old['models'] = {'V17':old['models']['V17']}
    for name,low,q,_ in previous(d,y,old):
        if name=='V17':
            yield name,low,q,None
    p,x = forecast(d)
    for name,r in frozen['models'].items():
        tail = inputs_for(d)[0][1] if name=='MOMENT' else p
        low,normal,late,tau = policy(tail,x,r)
        q,state = replay(y,low,normal,late)
        level = np.where(state>0,np.where(state<=5,late,normal),0)
        limit = np.where(state>0,tau*np.where(state<=5,r['late'],1.),0.)
        risk = np.where(state>0,tail[np.arange(len(q)),q],0.)
        yield name,low,q,(state,level,limit,risk)
