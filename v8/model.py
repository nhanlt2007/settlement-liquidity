"""Conditional quantile bands projected onto one-day-ahead Bellman actions."""
import json
from pathlib import Path
import numpy as np
from scipy.special import ndtr,ndtri
from v5.forecast import curves
from v6.select import V5
from v7.dp import forecast,kernel,transition,solve,action_table

ROOT = Path(__file__).resolve().parents[1]
V7 = json.loads((ROOT/'v7/results/frozen.json').read_text())
MODEL = V7['transition']
PRIOR = V5['parameters']
WINDOW = 120
PSEUDO = 180


def residuals(out,mu,sd,noise,signed):
    """Gaussian scores from the CDF of signed outflow minus inflow.

    The signed gap is observed after close. Its use avoids an atom at zero.
    """
    nodes,w = np.polynomial.hermite.hermgauss(32)
    threshold = out[:,None]+np.sqrt(2)*noise*nodes-signed[:,None]
    z = (mu[:,None]-np.log(np.maximum(threshold,1e-16)))/sd[:,None]
    return ndtri(np.clip(ndtr(z)@(w/np.sqrt(np.pi)),1e-6,1-1e-6))


def rolling(scores,bands,window=WINDOW,pseudo=PSEUDO):
    """Fit location/scale on [t-window,t), shrinking to N(0,1)."""
    if len(scores)!=len(bands) or len(scores)<=window or window<1 or pseudo<=0:
        raise ValueError('invalid calibration history')
    n = len(scores)-window
    past = np.lib.stride_tricks.sliding_window_view(scores,window)[:n]
    state = np.lib.stride_tricks.sliding_window_view(bands,window)[:n]
    match = state==bands[window:,None]
    count = match.sum(1)
    loc = (past*match).sum(1)/(count+pseudo)
    second = ((past**2*match).sum(1)+pseudo)/(count+pseudo)
    return loc,np.sqrt(np.maximum(second-loc**2,.01)),count


def signals(size,cash):
    """All 240 decisions use only through yesterday, including calibration."""
    x,a,b,c,s = forecast(size,PRIOR)
    a,b,c = a[-360:],b[-360:],c[-360:]
    signed = cash[-360:,0]-cash[-360:,1]
    score = residuals(a,b,c,s,signed)
    loss,prob,mean = curves(a[-240:],b[-240:],c[-240:],s)
    bands = np.digitize(a-np.exp(b+.5*c*c),[12.,22.])
    local = rolling(score,bands)
    global_fit = rolling(score,np.zeros_like(bands))
    return dict(x=x[-240:],loss=loss,prob=np.clip(prob,0,1),mean=mean,
                band=bands[-240:],count=local[2],loc=local[0],scale=local[1],
                global_loc=global_fit[0],global_scale=global_fit[1])


def calibrated(data,method):
    if method=='raw':
        return data['prob']
    if method not in ('state','global'):
        raise ValueError(method)
    prefix = 'global_' if method=='global' else ''
    z = ndtri(data['prob'])
    return ndtr((z+data[prefix+'loc'][:,None])/data[prefix+'scale'][:,None])


def quantile(prob,tail):
    """Smallest integer with P(Y>q) <= tail. Return 65 for an infeasible bound."""
    return np.minimum(65,(prob>np.asarray(tail)[...,None]).sum(1)).astype(np.int16)


def multiplier(data,tilt):
    # Positive tilt spends more probability of a miss when forecast needs are low.
    return np.exp(tilt*np.clip((19-data['mean'])/7,-1,1))


def limits(data,params,prob=None):
    if prob is None:
        prob = calibrated(data,params['method'])
    mult = multiplier(data,params['tilt'])
    lower = quantile(prob,params['floor']*mult)
    upper = quantile(prob,params['cap']*mult)
    safe = quantile(prob,params['guard']*mult)
    return lower,upper,safe


def project(table,limits):
    lower,upper,safe = limits
    if np.any(lower>upper):
        raise ValueError('inverted reserve bounds')
    base = np.clip(table[:,0],lower,upper)
    guard = np.maximum(table[:,1:],np.maximum(safe,base)[:,None])
    return np.column_stack((base,guard))


def bellman(prices):
    week = kernel(PRIOR,MODEL)
    return {p:solve(week,p) for p in sorted(set(prices))}


def plans(data,solutions):
    _,joint = transition(data['x'],data['prob'],MODEL)
    return {p:action_table(data['loss'],data['prob'],joint,v,p) for p,v in solutions.items()}
