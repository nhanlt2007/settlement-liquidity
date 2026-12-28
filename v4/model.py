"""Prior from completed development histories. Conditional inflow in log units."""
import numpy as np
from scipy.special import ndtr


def inputs(size):
    t=np.arange(len(size))
    phase=2*np.pi*t/7
    calendar=np.column_stack((np.ones(len(t)),np.sin(phase),np.cos(phase)))
    # All simulated histories start Monday. Ignore the first four rows in fits.
    x=np.zeros((len(t),7))
    x[:,:3]=calendar
    for lag in range(1,5):
        x[lag:,lag+2]=size[:-lag]
    return x


def pool(histories):
    xs=[]; logs=[]; ys=[]
    for size,cash in histories:
        xs.append(inputs(size)[4:360])
        logs.append(np.log(cash[4:360,1]))
        ys.append(cash[4:360,0])
    X=np.vstack(xs)
    y=np.concatenate(ys)
    u=np.concatenate(logs)
    b=np.linalg.lstsq(X,u,rcond=None)[0]
    a=np.linalg.lstsq(X[:,:3],y,rcond=None)[0]
    return dict(income=b.tolist(),outflow=a.tolist(),
                log_sd=float((u-X@b).std(ddof=7)),out_sd=float((y-X[:,:3]@a).std(ddof=3)))


def predictive(size,point,prior,weight):
    """Distribution of max(0, out - exp(log_income)) at each forecast origin."""
    x=inputs(size)[-len(point):]
    mu=x@prior['income']
    out=x[:,:3]@prior['outflow']
    level=out-np.exp(mu+prior['log_sd']**2/2)
    out=out+weight*(point-level)
    return out,mu


def curves(size,point,prior,weight):
    """Marginal normalized loss and P(Y > q) at all 66 actions.

    Gaussian quadrature over payment noise, conditioning on the outgoing shock.
    Integrate the decline of E[(Y-q)+ / max(1,optimal_cost(Y))] on each step.
    A fine grid near zero avoids approximating 1/optimal_cost with 1/E[Y].
    """
    out,mu=predictive(size,point,prior,weight)
    # Integrate over the smaller outflow noise; the conditional income CDF is analytic.
    z,w=np.polynomial.hermite.hermgauss(16)
    out_nodes=out[:,None]+prior['out_sd']*np.sqrt(2)*z
    def survival(q):
        available=out_nodes[:,None,:]-q[None,:,None]
        a=(np.log(np.maximum(available,1e-12))-mu[:,None,None])/prior['log_sd']
        return (ndtr(a)@(w/np.sqrt(np.pi)))
    # Each unit interval is split at the break of the oracle's piecewise-linear cost.
    left=np.arange(65)[:,None]
    steps=np.array([0,1/48,2/48,3/48,1/12,.3125,.5416666667,.7708333333,1.])
    edges=np.r_[(left+steps[:-1]).ravel(),65.]
    prob=survival(edges)
    mid=(edges[1:]+edges[:-1])/2
    oracle=np.maximum(1,np.minimum(np.ceil(mid),np.floor(mid)+12*(mid%1)))
    mass=(prob[:,:-1]-prob[:,1:])/oracle
    tail=prob[:,-1:]/65
    total=1-prob[:,0:1]+mass.sum(1,keepdims=True)+tail
    units=mass.reshape(len(point),65,-1)
    above=(np.cumsum(units.sum(2)[:,::-1],axis=1)[:,::-1]-units.sum(2))+tail
    within=(units*(mid%1).reshape(65,-1)).sum(2)
    increments=total-12*(above+within)
    loss=np.column_stack([np.zeros(len(point)),np.cumsum(increments,axis=1)])
    return loss, prob[:,::8]


def select(loss, survival, penalty):
    """Extra loss penalizes one shortage event, with multiplier set by history."""
    return np.argmin(loss+np.asarray(penalty)[...,None]*survival,axis=-1)


def decision_table(loss, survival, params):
    """Actions indexed by days remaining under protection, 0..29.

    The marginal penalty for a second miss can fall toward expiry (decay),
    stay flat, or rise near expiry (restart). A second miss restarts the
    rolling protection period, even if consecutive shortages occur.
    """
    base=params['base']
    guard=params['guard']
    strength=params['shape']
    # Piecewise constant by week, to limit the search space.
    prices=[base]+[guard*np.exp(strength*(i-2)/2) for i in range(5)]
    by_band=np.stack([select(loss,survival,z) for z in params.get("prices",prices)],axis=-1)
    return by_band


def band(remaining):
    # 1-6, 7-12, 13-18, 19-24, 25-29.
    return (remaining+5)//6


def apply(table,y):
    """Return the reserve, guard age state, and cost of the guard versus base."""
    remaining=0
    for actions,actual in zip(table,y,strict=True):
        amount=int(actions[band(remaining)])
        yield amount,remaining,int(amount-actions[0])
        remaining=29 if actual>amount else max(0,remaining-1)


def bellman(loss, survival, penalty):
    """Stationary opportunity cost averaged over development forecasts.

    State 0 is free. State d>0 has d protected decisions left. The next state
    is 29 on a miss or max(0,d-1) on success. Treat tomorrow's forecast as an
    independent draw from the empirical pool (an approximation).
    """
    # Approximate the expected optimal objective for any event price with
    # a piecewise linear envelope computed once from the development paths.
    grid=np.r_[0.,np.geomspace(.001,penalty+500.,180)]
    val=np.array([np.min(loss+p*survival,axis=1).mean() for p in grid])
    prev=np.maximum(np.arange(30)-1,0)
    active=(np.arange(30)>0)
    V=np.zeros(30)
    for _ in range(1000):
        price=penalty*active+V[29]-V[prev]
        u=V[prev]+np.interp(price,grid,val)
        u-=u[0]
        if np.max(abs(u-V))<1e-7:
            break
        V=u
    bands=[0,3,9,15,21,27]
    return price[bands].tolist()
