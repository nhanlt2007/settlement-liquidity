"""Risk estimation from past closings. All prospective amounts fit in twelve slots."""
import json
import numpy as np
from v11.model import options,plan
from v12.model import forecast,lagged,inputs,reserve,signals
from v13.data import ROOT,K,SLOTS

FROZEN = ROOT/'v13/results/frozen.json'


def check(d):
    n = len(d['size'])
    if d['gross'].shape!=(n,K) or d['orders'].shape!=(n,3):
        raise ValueError('Expected 12 booking slots and 3 expense slots')


def cluster(d):
    # Under independent reversals the daily fraction has variance p(1-p)/32.
    # Estimate excess variation from past closures, excluding today's outcome.
    p = lagged(d['cancel'],120)
    v = np.maximum(0,lagged(d['cancel']**2,120)-p**2)
    return np.clip((v*SLOTS/np.maximum(p*(1-p),.005)-1.6)/2.8,0,1)


def params(d,ratio):
    check(d)
    if ratio==0:
        return forecast(d,K,adapt=False)
    if ratio==1:
        return forecast(d,K)
    # Blend the independent correction and the uncorrected forecast.
    return ratio*forecast(d,K)+(1-ratio)*forecast(d,K,adapt=False)


def context(d):
    check(d)
    unavailable = (d['gross']==0).all(1)&(d['orders']==0).all(1)
    return np.column_stack((cluster(d),unavailable.astype(float)))


def features(d):
    check(d)
    return np.column_stack((signals(d,K),context(d)))


def pricing(values,ctx):
    loss,p,mean,nxt = values
    penalty,_ = options(values,1800)
    # More expensive protection in periods of clustered reversals.
    corr,offline = ctx.T
    addon = np.rint(3*corr+offline).astype(int)
    return penalty,addon


def policies(d,frozen):
    # Keep the same budget even for reliability and diagnostic baselines.
    from v13.split import factor
    methods = {}
    ctx = context(d)[-240:]
    models = frozen['models']
    forecasts = {}
    for ratio in (0.,.5,1.):
        primary = models['V13']['ratio']==ratio
        values = inputs(params(d,ratio)[360 if primary else 480:])
        if primary:
            point = np.r_[np.zeros(360),values[2]]
        forecasts[ratio] = tuple(v[-240:] for v in values)
    methods['V11'] = reserve(forecasts[0.],.65,0),forecasts[0.][2]
    methods['V12_K12'] = reserve(forecasts[1.],1.35,1e-5),forecasts[1.][2]
    prices = {k:pricing(v,ctx) for k,v in forecasts.items() if k>0}
    for name,r in models.items():
        ratio = r['ratio']
        loss,_,mean,_ = forecasts[ratio]
        if ratio not in prices:
            prices[ratio] = pricing(forecasts[ratio],ctx)
        penalty,addon = prices[ratio]
        guard_loss,guard_prob = forecasts[r['guard']][:2]
        guard = (guard_loss+r['price']*guard_prob).argmin(1)
        high = np.minimum(65,guard+r['buffer']*addon)
        weight = (r['weight']*factor(mean,r['slope']))[:,None]
        methods[name] = plan(loss,penalty,high,weight),mean
    return methods,point


def load():
    return json.loads(FROZEN.read_text())
