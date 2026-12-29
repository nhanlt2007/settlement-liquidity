"""Day-ahead mixture of cancellation exposure and unannounced outflow shocks."""
from math import comb
import numpy as np
from scipy.special import ndtr
from v11.model import FILTER,N,quadrature
from v12.model import RATIO,signals,lagged
from v13.data import K,SLOTS
from v13.model import check
from v5.forecast import calendar,state_space


def regimes(d):
    """Infer clustered reversals and shock probability using pre-close signals."""
    check(d)
    rev,rate = d['revision'],d['cancel']
    seen = (d['gross']>0).sum(1)+(d['orders']>0).sum(1)
    long = lagged(rev,360)
    avg = lagged(rate,360)
    variance = np.maximum(0,lagged(rate**2,360)-avg**2)
    ratio = SLOTS*variance/np.maximum(avg*(1-avg),.005)
    cluster = (ratio>2.15)&(long<.5)
    ordinary = (long>.10)&(long<.57)&(~cluster)
    # Count unavailable notices only on live days. Use the closing revision
    # likelihood to update tomorrow's prior, never today's forecast.
    ll = (15-seen)*np.log(.45/.15)+seen*np.log(.55/.85)
    feedback = 1.5*(np.log(.45**2/1.2**2)+rev*(1/.45**2-1/1.2**2))
    prob = np.zeros(len(rev))
    posterior = 0.
    for t in range(len(rev)):
        prior = .004*(1-posterior)+.956*posterior
        odds = np.log(prior/(1-prior))+(ll[t] if seen[t] else 0.)
        prob[t] = 1/(1+np.exp(-odds))
        posterior = 1/(1+np.exp(-np.clip(odds+feedback[t],-60,60)))
    # Discrete stationary regimes from the archived synthetic stress design.
    base_rate = np.select([long<.008,long<.10,long<.57],[0.,.01,.03],.08)
    sd = np.select([long<.008,long<.10,long<.57],[0.,.20,.45],.90)
    return base_rate,sd,cluster,prob*ordinary,(15-seen)/15


def components(rate,sd,cluster,shock):
    """Condition on number of revoked merchants, or normal vs shock state."""
    share = np.arange(9)/8
    mass = np.array([comb(8,h) for h in range(9)])*rate[:,None]**np.arange(9)*(
        1-rate[:,None])**np.arange(8,-1,-1)
    for h,z in enumerate(share):
        w = np.where(cluster,mass[:,h],(1-shock) if h==0 else shock if h==1 else 0.)
        if w.any():
            yield w,np.where(cluster,z,.12 if h==1 else rate),np.where(cluster,sd,1.2 if h==1 else sd)


def exposure(d):
    """Kalman prior updated by available gross notices only, on the V13 interface."""
    amount,logs,m,known,s = signals(d,K).T[:5]
    cal = calendar(len(m))
    a,b,c = state_space(d['size'],FILTER)
    prior = c*c-FILTER['invoice']
    gain = prior*m/(prior*m+N*FILTER['noise'])
    x = b-cal@FILTER['income']
    x += gain*(logs-cal@FILTER['size']-x)
    prior *= 1-gain
    unit = np.exp(cal@FILTER['income']+x+.5*FILTER['invoice'])/N
    # Condition on cancellation of the largest disclosed order. Integrate
    # smaller cancellations by their first two moments within each component.
    peak = RATIO*d['gross'].max(1)
    rest = RATIO*amount-peak
    sq = np.maximum(0,RATIO**2*(d['gross']**2).sum(1)-peak**2)
    return np.column_stack((a*(1-s/4)+known,FILTER['pay_sd']**2*(1-s/4),
                            unit,prior,m,peak,rest,sq))[-240:]


def inputs(d):
    rate,sd,cluster,shock,missing = (a[-240:] for a in regimes(d))
    out,noise,unit,prior,m,peak,rest,sq = exposure(d).T
    p = np.zeros((len(m),66))
    z,w,_,_ = quadrature(10)
    grid = np.arange(66)
    for weight,r,revision in components(rate,sd,cluster,shock):
        remaining = SLOTS-m
        count = N-m-r*remaining
        var = np.log1p(np.expm1(FILTER['invoice'])*N/count+remaining*r*(1-r)/count**2)
        mu = np.log(unit*count)-.5*var
        scale = np.sqrt(prior+var)
        spread = np.sqrt(noise+3*revision**2+r*(1-r)*sq)
        center = out-(1-r)*rest
        for mix,paid in ((weight*r,center),(weight*(1-r),center-peak)):
            ix = np.flatnonzero(mix)
            if not len(ix):
                continue
            cash = paid[ix,None]+spread[ix,None]*z
            u = (np.log(np.maximum(cash[:,None,:]-grid[None,:,None],1e-16))
                 -mu[ix,None,None])/scale[ix,None,None]
            p[ix] += mix[ix,None]*(ndtr(u)@w)
    stress = np.clip((sd-.45)/.45,0,1)
    return np.clip(p,0.,1.),np.column_stack((stress,cluster,shock,missing))
