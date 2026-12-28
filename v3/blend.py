"""Causal seasonal forecast with a rolling risk budget and V2 point anchor."""
from datetime import date
import math

import numpy as np


def seasonal(days, log_size, cash, start, cfg):
    """Fit log incoming and outgoing separately using completed days only."""
    phase = 2*np.pi*np.array([date.fromisoformat(day).weekday() for day in days])/7
    cal = np.column_stack([np.ones(len(days)),np.sin(phase),np.cos(phase)])
    X = np.zeros((len(days),6))
    X[:,:3] = cal
    for lag in range(1,4):
        X[lag:,2+lag] = log_size[:-lag]
    results=[]
    for t in range(start,len(days),cfg["window"]):
        end=t-cfg["calibration"]
        tr=slice(3,end)
        nxt=slice(t,t+cfg["window"])
        # Forecast gross receipts on the log scale, then recover the mean.
        income=np.log(np.maximum(cash[tr,1],.001))
        incoming=np.linalg.lstsq(X[tr],income,rcond=None)[0]
        outgoing=np.linalg.lstsq(cal[tr],cash[tr,0],rcond=None)[0]
        sigma_log=(income-X[tr]@incoming).std(ddof=X.shape[1])
        sigma_out=(cash[tr,0]-cal[tr]@outgoing).std(ddof=cal.shape[1])
        inflow=np.exp(X[nxt]@incoming+.5*sigma_log**2)
        outflow=cal[nxt]@outgoing
        cv=math.sqrt(math.expm1(sigma_log**2))
        deviation=np.hypot(sigma_out,inflow*cv)
        skew=-(cv*cv+3)*cv*(inflow*cv/np.maximum(deviation,1e-9))**3
        results.extend(zip(outflow-inflow,deviation,skew))
    return np.array(results)


def paths(days, log_size, cash, point, cfg):
    start=len(days)-len(point)
    forecast=seasonal(days,log_size,cash,start,cfg)
    return np.column_stack([point,forecast])


def candidate(forecasts, params, cfg):
    """Base and guarded reserves precomputed without using the target."""
    p, mean, sigma, skew = forecasts.T
    weight = params['weight']
    center = weight*p+(1-weight)*mean
    # The V2 point may be biased; a margin is chosen jointly with its weight.
    step, cap = cfg['step_million'], cfg['budget_million']

    def amount(z):
        # More protection can be cheaper in normalized units on high-demand days.
        z = z + params.get("tilt",0.)*np.clip((center-20.)/6.,-1.5,1.5)
        # First-order skew adjustment, clipped for small-sample stability.
        correction = np.clip(skew*(z*z-1)/6, -.45, .45)
        raw = center+sigma*(z+correction)
        return np.clip(np.floor(raw/step+.5)*step, 0, cap)
    return amount(params['base']),amount(params['guard'])


def decide(low, high, y, cfg):
    """One counter over the full stream. Resolve actuals only after each decision."""
    n = cfg['window']
    limit = math.ceil(n*cfg['alpha'])-1
    previous = []
    for base, guarded, actual in zip(low,high,y,strict=True):
        count = sum(previous)
        amount = guarded if count>=limit else base
        yield float(amount),count
        previous = (previous+[int(actual>amount)])[-(n-1):] if n>1 else []
