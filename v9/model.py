"""Failure-probability Bellman frontier and a model-conditional dual bound."""
from dataclasses import dataclass
import numpy as np
from scipy.special import ndtr,ndtri
from v5.forecast import calendar
from v7.dp import PREV, DAYS
from v8.model import PRIOR,MODEL


def loss_curve(out,mu,sd,noise):
    """Absolute conditional normalized regret on a discretized demand distribution.

    Integrate Gaussian outgoing shocks. Split at each oracle switch k+1/12.
    Preserve the atoms Y=0 and Y>65 (last cell represented by 66).
    """
    z,w = np.polynomial.hermite.hermgauss(24)
    w /= np.sqrt(np.pi)
    knots = np.r_[np.arange(4)/48,1/12+np.arange(8)*11/96]
    edges = np.r_[(np.arange(65)[:,None]+knots).ravel(),65.]
    mid = (edges[1:]+edges[:-1])/2
    y = np.r_[0.,mid,66.]
    grid = np.arange(66)
    cost = grid+12*np.maximum(0,y[:,None]-grid)
    oracle = cost.min(1,keepdims=True)
    regret = (cost-oracle)/np.maximum(1,oracle)
    loss,prob = [],[]
    sd = np.broadcast_to(sd,mu.shape)
    for i in range(0,len(mu),64):
        sl = slice(i,i+64)
        paid = out[sl,None]+np.sqrt(2)*noise*z
        available = paid[:,None,:]-edges[None,:,None]
        u = (np.log(np.maximum(available,1e-16))-mu[sl,None,None])/sd[sl,None,None]
        tail = np.clip(ndtr(u)@w,0,1)
        mass = np.column_stack((1-tail[:,0],-np.diff(tail,axis=1),tail[:,-1]))
        loss.append(mass@regret)
        prob.append(tail[:,::len(knots)])
    return np.vstack(loss),np.vstack(prob)


def joint_grid(x,prob,grid,model):
    """Couple a miss and next volume with a Gaussian copula and grid interpolation."""
    nodes,w = np.polynomial.hermite.hermgauss(64)
    nodes *= np.sqrt(2)
    w /= np.sqrt(np.pi)
    corr = model['corr']
    weights = np.zeros((len(x),len(grid)))
    joint = np.zeros((*prob.shape,len(grid)))
    for i in range(0,len(x),128):
        sl = slice(i,i+128)
        state = model['rho']*x[sl,None]+model['innovation']*nodes
        u = np.clip((state-grid[0])/(grid[1]-grid[0]),0,len(grid)-1)
        left = np.minimum(u.astype(int),len(grid)-2)
        mat = np.zeros((*u.shape,len(grid)))
        a,b = np.indices(u.shape)
        mat[a,b,left] = (1-(u-left))*w
        mat[a,b,left+1] = (u-left)*w
        weights[sl] = mat.sum(1)
        p = prob[sl]
        cond = ndtr((ndtri(p)[:,:,None]-corr*nodes)/np.sqrt(1-corr**2))
        marginal = cond@w
        down = np.minimum(1,p/np.maximum(marginal,1e-300))
        up = np.maximum(0,(p-marginal)/np.maximum(1-marginal,1e-300))
        joint[sl] = (cond*down[:,:,None]+(1-cond)*up[:,:,None])@mat
    return weights,joint


@dataclass
class World:
    grid: np.ndarray
    model: dict
    week: list
    initial: np.ndarray

    @classmethod
    def fit(cls,n=49,spread=1.,corr=None):
        grid = np.linspace(-.36,.36,n)
        f = PRIOR['filter']
        cal = calendar(7)
        x = np.tile(grid,7)
        out = np.repeat(cal@f['out'],n)
        mu = np.repeat(cal@f['income'],n)+x
        model = dict(MODEL)
        if corr is not None:
            model['corr'] = corr
        loss,p = loss_curve(out,mu,model['log_sd']*spread,f['pay_sd']*spread)
        t,j = joint_grid(x,p,grid,model)
        week = [tuple(v.reshape((7,n)+v.shape[1:])[d] for v in (loss,t,j)) for d in range(7)]
        # Long-run distribution of the exogenous forecast state.
        initial = np.full(n,1/n)
        for _ in range(500):
            updated = initial@t[:n]
            if np.max(np.abs(initial-updated))<1e-13:
                initial = updated
                break
            initial = updated
        return cls(grid,model,week,initial)


def evaluate_step(loss,t,j,v,free,price,once):
    """Return Bellman objectives for all actions and countdown states.

    After the first repeat the dual relaxation permits pointwise minimum loss.
    The actual replay always restarts protection, even after a repeat.
    """
    good = v[:,PREV]
    bad = np.repeat(v[:,29:30],30,axis=1)
    if once:
        bad[:,1:] = free[:,None]
    bad[:,1:] += price
    delta = bad-good
    return loss[:,:,None]+(t@good)[:,None,:]+j@delta,delta


def propagate(j,t,actions,future,repeat):
    """Expected continuation for a fixed policy. repeat can be absorbing."""
    idx = np.arange(len(t))[:,None]
    event = j[idx,actions]
    no = t[:,None,:]-event
    return (np.einsum('idk,kd->id',no,future[:,PREV])+
            np.einsum('idk,kd->id',event,repeat))


def solve(world,price,once=True,days=DAYS,start=480,keep=False):
    """Minimize total model regret + price times first failure (or repeat count)."""
    n = len(world.grid)
    v = np.zeros((n,30))
    free = np.zeros(n)
    risk = np.zeros_like(v)
    actual = np.zeros_like(v)
    expected_count = np.zeros_like(v)
    deltas = np.empty((days,n,30)) if keep else None
    for i in reversed(range(days)):
        loss,t,j = world.week[(start+i)%7]
        obj,delta = evaluate_step(loss,t,j,v,free,price,once)
        if keep:
            deltas[i] = delta
        actions = obj.argmin(1)
        v = np.take_along_axis(obj,actions[:,None,:],axis=1)[:,0,:]
        free = loss.min(1)+t@free
        bad = np.ones_like(risk)
        bad[:,0] = risk[:,29]
        risk = propagate(j,t,actions,risk,bad)
        bad_count = np.repeat(expected_count[:,29:30],30,axis=1)
        bad_count[:,1:] += 1
        expected_count = propagate(j,t,actions,expected_count,bad_count)
        actual = (loss[np.arange(n)[:,None],actions]+
                  propagate(j,t,actions,actual,np.broadcast_to(actual[:,29:30],actual.shape)))
    initial = world.initial
    objective = float(initial@v[:,0])
    p = float(initial@risk[:,0])
    repeats = float(initial@expected_count[:,0])
    mean = float(initial@actual[:,0])/days
    relaxed = (objective-price*(p if once else repeats))/days
    return dict(price=price,once=once,objective=objective,relaxed=relaxed,
                model_regret=mean,risk=p,repeats=repeats,suite_pass=(1-p)**20,
                no_constraint=float(initial@free)/days),deltas


def policy(loss,joint,deltas):
    """Evaluate the discrete continuation value using the continuous forecast today."""
    result = np.empty((len(loss),30),dtype=np.int16)
    for i in range(0,len(loss),DAYS):
        sl = slice(i,i+DAYS)
        obj = joint[sl]@deltas[:len(loss[sl])]
        obj += loss[sl,:,None]
        result[sl] = obj.argmin(1)
    return result


def lower_bound(frontier,budget,days=DAYS):
    """Weak duality. Only the first-failure objective bounds a path chance constraint."""
    return max((r['objective']-r['price']*budget)/days for r in frontier if r['once'])
