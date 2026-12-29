"""Adaptive cost of guarding against a second shortage in a rolling month."""
import json
import numpy as np
from v13.data import ROOT, K, SLOTS
from v13.model import check
from v12.model import lagged,inputs
from v14.model import objectives
from v15.model import DEV as OLD,posterior,regime as legacy,base,guard,table

DEV = [*OLD,*range(151001,151101)]


def load():
    return json.loads((ROOT/'v16/results/frozen.json').read_text())


def regime(d):
    """Filter the chance of a high-noise episode, before closing today's ledger."""
    check(d)
    cancel,rev = d['cancel'],d['revision']
    observed = (d['orders']>0).sum(1)+(d['gross']>0).sum(1)
    history = lagged(rev,180)
    # Estimate normal conditions from robust historical summaries.
    delayed = np.where(observed>0,1-observed/15,0.)
    delay = lagged(delayed,180)/np.maximum(.01,lagged((observed>0).astype(float),180))
    p = lagged(cancel,180)
    var = np.maximum(0,lagged(cancel**2,180)-p**2)
    group = np.clip((SLOTS*var/np.maximum(p*(1-p),.005)-2)/2.5,0,1)
    group *= np.clip((.40-history)/.16,0,1)
    # Transition prior and likelihoods for a temporary jump. A blackout is
    # missing evidence, not fifteen observations supporting a high-noise state.
    # Parameters describe stress levels from the development protocol.
    ratio = (15-observed)*np.log(.45/.15)+observed*np.log(.55/.85)
    feedback = 1.5*(np.log(.45**2/1.2**2)+rev*(1/.45**2-1/1.2**2))
    post = 0.
    prob = np.empty(len(rev))
    for i in range(len(rev)):
        prior = .012*(1-post)+.95*post
        odds = np.log(prior/(1-prior))+(ratio[i] if observed[i] else 0.)
        prob[i] = 1/(1+np.exp(-odds))
        post = 1/(1+np.exp(-np.clip(odds+feedback[i],-60,60)))
    # Stable high-noise series have sustained, rather than episodic, delays.
    persistent = (delay>.255)&(history>.57)&(lagged(rev,360)>.55)
    ordinary = (delay>.09)&(~persistent)
    mix = np.where(ordinary,prob,0.)
    rate = np.where(ordinary,.03+.09*mix,p)
    variance = np.where(ordinary,.45**2+(1.2**2-.45**2)*mix,history)
    return rate,variance,group,mix


def forecast(d):
    # Adjust V15's cash and variance moments for the new regime estimates.
    x,a,b,c,noise,prior = posterior(d).T
    rate,v,g,mix = regime(d)
    from v12.model import RATIO,N,FILTER
    m = (d['gross']>0).sum(1)
    n = SLOTS-m
    old = legacy(d)[0]
    effective = N-m-rate*n
    original = N-m-old*n
    invoice = np.log1p(np.expm1(FILTER['invoice'])*N/effective+n*rate*(1-rate)/effective**2)
    mu = b+np.log(effective/original)+.5*(c**2-prior-invoice)
    sd = np.sqrt(prior+invoice)
    amount = RATIO*d['gross'].sum(1)
    center = a+(rate-old)*amount
    unit = np.exp(mu+.5*sd**2)/effective
    booked = RATIO**2*(d['gross']**2).sum(1)
    pairs = np.maximum(0,(amount+n*unit)**2-booked-n*unit**2)
    s = (d['orders']>0).sum(1)
    extra = mix*(1-mix)*(.09*(amount+n*unit))**2
    spread = np.sqrt(FILTER['pay_sd']**2*(1-s/4)+3*v+rate*(1-rate)*(booked+g*pairs/8)+extra)
    severity = np.clip((np.sqrt(v)-.45)/.45+.45*g,0,1)
    # Reversals grouped by merchant and uncertain transitions produce fat tails.
    uncertainty = np.maximum(g,4*mix*(1-mix))
    ctx = np.column_stack((severity,uncertainty,(s==0)&(m==0)))
    return np.column_stack((x,center,mu,sd,spread,prior))[-240:],ctx[-240:]


def hazard(mean,ctx,r):
    """Daily model tail allowance before the age-of-miss multiplier."""
    severity,uncertain,offline = ctx.T
    # Allocate more risk where normalized holding loss is more expensive.
    level = np.clip((20-mean)/12,-1,1)
    return (r['tail']*np.exp(r['tilt']*level + r['stress']*severity
                            -r['pad']*(uncertain+.5*offline)))


def phase(remaining):
    # 1..9 days left, 10..19 days left, or 20..29 days left.
    return np.where(remaining<10,1.,np.where(remaining<20,0.,-1.))


def plan(values,ctx,r):
    p,mean = values[1:3]
    low = base(objectives(values),p,r['alpha'],r['price'],.55)
    allowance = hazard(mean,ctx,r)
    bands = [np.maximum(low,guard(p,allowance[:,None]*np.exp(r['decay']*i))) for i in (1,0,-1)]
    return np.column_stack([low]+[bands[0]]*9+[bands[1]]*10+[bands[2]]*10),mean


def policies(d,frozen):
    from v15.model import load as old,curves,stress,flexible
    prev = curves(d)
    obj = objectives(prev)
    methods = {}
    for name in ('V15','FLEX'):
        r = old()['models'][name]
        low = base(obj,prev[1],r['alpha'],r['price'],r['slope'])
        methods[name] = table(low,flexible(prev[1],stress(d),r)),prev[2]
    pars,ctx = forecast(d)
    values = inputs(pars)
    for name,r in frozen['models'].items():
        methods[name] = plan(values,ctx,r)
    return methods
