"""Finite-horizon Bellman recursion for reserves on the original same-day ledger."""
import numpy as np
from scipy.special import ndtr, ndtri
from v5.forecast import calendar, curves, distribution

GRID = np.linspace(-.36,.36,25)
PREV = np.maximum(0,np.arange(30)-1)
DAYS = 240


def forecast(size, prior):
    out,mu,sd,noise = distribution(size,prior,.5)
    x = mu-calendar(len(mu))@prior['filter']['income']
    return x,out,mu,sd,noise


def estimate(histories, prior):
    """Estimate persistence and contemporaneous innovation dependence on train only."""
    sample = []
    for size,cash in histories:
        x,out,mu,sd,noise = forecast(size[:360],prior)
        inflow = np.exp(mu+.5*sd**2)
        scale = np.sqrt(noise**2+inflow**2*np.expm1(sd**2))
        surprise = (cash[:360,1]-cash[:360,0]+out-inflow)/scale
        sample.append(np.column_stack((x[7:-1],x[8:],surprise[7:-1],sd[7:-1])))
    now,nxt,resid,sd = np.vstack(sample).T
    rho = (now@nxt)/(now@now)
    innovation = nxt-rho*now
    return dict(rho=float(rho),innovation=float(innovation.std()),
                corr=float(np.clip(np.corrcoef(innovation,resid)[0,1],-.95,.95)),
                log_sd=float(sd.mean()))


def transition(x,prob,model):
    """Joint P(next grid bin, Y>q). Couple next volume with today's cash surprise.

    A Gaussian copula gives the conditional shortage probability given the
    standardized next volume innovation. Positive weights interpolate between
    grid nodes. Correct integration error without changing either marginal.
    """
    nodes,w = np.polynomial.hermite.hermgauss(64)
    nodes *= np.sqrt(2)
    w /= np.sqrt(np.pi)
    corr = model['corr']
    trans = np.zeros((len(x),len(GRID)))
    joint = np.empty((*prob.shape,len(GRID)))
    for start in range(0,len(x),128):
        sl = slice(start,start+128)
        state = model['rho']*x[sl,None]+model['innovation']*nodes
        u = np.clip((state-GRID[0])/(GRID[1]-GRID[0]),0,len(GRID)-1)
        lo = np.minimum(u.astype(int),len(GRID)-2)
        weights = np.zeros((*lo.shape,len(GRID)))
        i,j = np.indices(lo.shape)
        weights[i,j,lo] = (1-(u-lo))*w
        weights[i,j,lo+1] = (u-lo)*w
        trans[sl] = weights.sum(1)
        p = np.clip(prob[sl],0,1)
        cond = ndtr((ndtri(p)[:,:,None]-corr*nodes)/np.sqrt(1-corr**2))
        mass = cond@w
        # Scale down misses or non-misses according to the sign of the error.
        down = np.minimum(1,p/np.maximum(mass,1e-300))
        up = np.maximum(0,(p-mass)/np.maximum(1-mass,1e-300))
        cond = cond*down[:,:,None]+(1-cond)*up[:,:,None]
        joint[sl] = cond@weights
    return trans,joint


def kernel(prior,model):
    f = prior['filter']
    cal = calendar(7)
    out = np.repeat(cal@f['out'],len(GRID))
    mu = np.repeat(cal@f['income'],len(GRID))+np.tile(GRID,7)
    loss,prob,_ = curves(out,mu,np.full_like(mu,model['log_sd']),f['pay_sd'])
    trans,joint = transition(np.tile(GRID,7),prob,model)
    return [tuple(a.reshape((7,len(GRID))+a.shape[1:])[d]
                  for a in (loss,prob,trans,joint)) for d in range(7)]


def penalties(price,shape):
    # A repeat is one event. Optionally weight it by overlap duration.
    return price*np.where(np.arange(30)>0,(np.arange(30)/15.)**shape,0.)


def objectives(loss,prob,trans,joint,future,penalty):
    """Axes are current volume, action, days remaining. Miss resets to 29."""
    good = future[:,PREV]
    delta = future[:,29:30]-good
    return (loss[:,:,None]+prob[:,:,None]*penalty+
            (trans@good)[:,None,:]+joint@delta)


def solve(week,price,shape=0.,padding=0,hard=False):
    """Backward induction. Only future value differences affect today's action."""
    pen = penalties(price,shape)
    future = np.zeros((len(GRID),30))
    differences = np.empty((DAYS,len(GRID),30))
    for i in reversed(range(DAYS+padding)):
        if i<DAYS:
            differences[i] = future[:,29:30]-future[:,PREV]
        obj = objectives(*week[(480+i)%7],future,pen)
        future = obj.min(1)
        if hard:
            future[:,1:] = obj[:,-1,1:]
        # Remove action-independent values for numerical stability.
        future -= future[:,:1]
    return differences


def action_table(loss,prob,joint,differences,price,shape=0.,hard=False):
    """Re-evaluate all actions at the continuous, causal forecast, not a bin center."""
    pen = penalties(price,shape)
    table = np.empty((len(loss),30),dtype=np.int16)
    for first in range(0,len(loss),240):
        sl = slice(first,first+240)
        obj = joint[sl]@differences[:len(loss[sl])]
        obj += loss[sl,:,None]
        obj += prob[sl,:,None]*pen
        table[sl] = obj.argmin(1)
    if hard:
        table[:,1:] = 65
    return table


def replay(table,y):
    """One step per date. Never reset state at forecast refits."""
    state = 0
    for row,actual in zip(table,y,strict=True):
        q = int(row[state])
        yield q,state
        state = 29 if actual>q else max(0,state-1)
