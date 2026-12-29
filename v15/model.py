"""SAFE successor. Forecast from lagged closings and currently available notices."""
import json
import numpy as np
from v11.model import FILTER,N
from v12.model import RATIO,lagged,signals,inputs
from v13.data import ROOT,K,SLOTS,DEV as ORIGINAL
from v13.model import check,params
from v14.model import objectives,mix
from v5.forecast import calendar,state_space

DEV = [*ORIGINAL,*range(141001,141051)]


def load():
    return json.loads((ROOT/'v15/results/frozen.json').read_text())


def regime(d):
    """Use long estimates in stable periods and respond to joint changes in delays and revisions."""
    check(d)
    cancel,rev = d['cancel'],d['revision']
    delay = np.mean(d['gross']==0,1)
    live = (delay<1)|(d['orders']>0).any(1)
    delay = np.where(live,delay,lagged(delay,30))
    slow,fast = lagged(rev,120),lagged(rev,4)
    shift = (fast>1.9*slow+.04)&(lagged(delay,4)>.27)
    sudden = live&(delay>=.50)&(lagged(delay,20)<.26)&(slow>.05)
    # A stable low-revision floor is useful immediately after an interruption.
    normal = (lagged(delay,4)<.23)&(fast<.6*slow)
    def smooth(z):
        return np.where(shift,.85*lagged(z,5)+.15*lagged(z,15),
                        np.where(normal,lagged(z,6),.7*lagged(z,120)+.3*lagged(z,15)))
    p = smooth(cancel)
    v = smooth(rev)
    p = np.where(sudden,np.maximum(p,.075),p)
    v = np.where(sudden,np.maximum(v,.75),v)
    # Excess dispersion relative to 32 independent cancellations in a day.
    rate = lagged(cancel,180)
    var = np.maximum(0,lagged(cancel**2,180)-rate**2)
    group = np.clip((SLOTS*var/np.maximum(rate*(1-rate),.005)-2)/2.5,0,1)
    group *= np.clip((.45-slow)/.20,0,1)
    return p,v,group


def posterior(d):
    p,rev,group = regime(d)
    f = FILTER
    amount,logs,m,known,s = signals(d,K).T[:5]
    cal = calendar(len(m))
    a,b,c = state_space(d['size'],f)
    x = b-cal@f['income']
    prior = c**2-f['invoice']
    gain = prior*m/(prior*m+N*f['noise'])
    x += gain*(logs-cal@f['size']-x)
    prior *= 1-gain
    unknown = SLOTS-m
    effective = N-m-p*unknown
    invoice = np.log1p(np.expm1(f['invoice'])*N/effective+unknown*p*(1-p)/effective**2)
    b = cal@f['income']+x+np.log(effective/N)+.5*(f['invoice']-invoice)
    c = np.sqrt(prior+invoice)
    a = a*(1-s/4)+known-RATIO*(1-p)*amount
    # Pairwise covariance for two reversal slots sharing one of eight merchants.
    unit = np.exp(b+.5*c**2)/effective
    booked = RATIO**2*(d['gross']**2).sum(1)
    pairs = np.maximum(0,(RATIO*amount+unknown*unit)**2-booked-unknown*unit**2)
    noise = np.sqrt(f['pay_sd']**2*(1-s/4)+3*rev+p*(1-p)*(booked+group*pairs/8))
    return np.column_stack((x,a,b,c,noise,prior))


def curves(d):
    return inputs(posterior(d)[-240:])


def base(obj,p,alpha,price,slope):
    # At the end, a first miss can trigger at most the remaining days of protection.
    horizon = np.minimum(29,239-np.arange(len(p))%240)/29
    remaining = horizon*(1+slope*(1-horizon))
    return (mix(obj,alpha)+(price/20*remaining[:,None])*p).argmin(1)


def guard(prob,tail):
    return np.minimum(65,(prob>tail).sum(1))


def policies(d,frozen):
    from v14.model import load as previous
    from v13.model import pricing
    legacy = previous()['models']
    original = inputs(params(d,1.)[-240:])
    penalty,_ = pricing(original,np.zeros((240,2)))
    old_obj = objectives(original)
    methods = {}
    for name in ('SAFE','V14'):
        r = legacy[name]
        low = (mix(old_obj,r['alpha'])+r['weight']*penalty).argmin(1)
        high = guard(original[1],r['tail'])
        methods[name] = table(low,high),original[2]
    values = curves(d)
    obj = objectives(values)
    for name,r in frozen['models'].items():
        lo = base(obj,values[1],r['alpha'],r['price'],r['slope'])
        hi = flexible(values[1],stress(d),r)
        methods[name] = table(lo,hi),values[2]
    return methods


def table(low,high):
    return np.column_stack((low,np.repeat(np.maximum(low,high)[:,None],29,axis=1)))


def stress(d):
    # Intensity available before the decision. Avoid relying on scenario labels.
    _,rev,group = regime(d)
    return np.clip((np.sqrt(rev)-.22)/.63+.62*group,0,1)[-240:]


def flexible(prob,z,spec):
    # Interpolate tail tolerances on log scale between stable and volatile conditions.
    tail = spec['tail']*(spec['upper']/spec['tail'])**z
    return guard(prob,tail[:,None])
