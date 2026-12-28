"""Compact forecaster. Train on lagged sums and periodic features only."""
import math
from datetime import date
import numpy as np
import torch


def compact(features, days):
    z = np.zeros((len(days), 7))
    for t in range(3,len(days)):
        w = 2*math.pi*date.fromisoformat(days[t]).weekday()/7
        gross, net, _, abstain, review = features[t-1]
        # Exception share and unreleased fraction are bounded. No future cash.
        z[t] = [gross,features[t-2,0],features[t-3,0],math.sin(w),math.cos(w),
                abstain+review,1-net/max(gross,1e-6)]
    return z


def compact_fit(x,y,end,q,cfg,spo_plus,weight):
    train = x[7:end]
    center = train.mean(0)
    scale = np.maximum(train.std(0),1e-6)
    def transform(rows):
        return np.clip((rows-center)/scale,-4,4)
    X = torch.from_numpy(transform(train))
    target = torch.from_numpy(y[7:end].copy())
    # Limit the leverage of historical payment shocks on the central forecast.
    mid = target.median()
    spread = (target-mid).abs().median().clamp_min(1.)
    target = target.clamp(max=mid+6*spread)
    grid = torch.from_numpy(q)
    ridge = torch.tensor([.01]*5+[.5,.5],dtype=X.dtype)
    beta = torch.linalg.solve(X.T@X/len(X)+ridge.diag(),X.T@(target-target.mean())/len(X))
    offset = target.mean()
    if weight:
        oracle = (cfg["holding"]*grid+cfg["shortage"]*torch.relu(target[:,None]-grid)).amin(1)
        denom = oracle.clamp_min(cfg["holding"]*cfg["step_million"])**cfg.get("power",1)*10**(1-cfg.get("power",1))
        beta.requires_grad_()
        offset.requires_grad_()
        opt = torch.optim.Adam([beta,offset],lr=.025)
        for _ in range(40):
            pred = X@beta+offset
            anchor = ((pred-target).square().mean()+(beta.square()*ridge).sum())/spread.square()
            loss = anchor+weight*(spo_plus(pred,target,grid,cfg)/denom).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
    coef = beta.detach().numpy()
    intercept = float(offset.detach())
    return lambda rows: np.maximum(0,transform(rows)@coef+intercept)


def risk_limit(n, target):
    """Largest integer m for which m/n is strictly below target."""
    return math.ceil(n*target)-1


def bound(point, errors, alpha, elapsed, misses, cfg, quantile):
    """One-sided hybrid interval. Only previously resolved errors enter here."""
    from statistics import NormalDist
    if misses:
        effective = min(alpha,cfg["after_miss"])
    else:
        effective = min(.1,alpha+cfg["release"]*(elapsed/cfg["window"])**2)
    effective = max(effective,1/(len(errors)+1)+1e-10)
    empirical = quantile(errors,effective)
    normal = np.mean(errors)+np.std(errors)*NormalDist().inv_cdf(1-effective)
    mix = cfg["shrink"]
    margin = max(0.,(1-mix)*empirical+mix*normal)
    return point+margin,effective


def guard(upper,point,errors,misses,cfg,mode):
    """Floor on reserve, independent of the interval used to score coverage."""
    if misses < risk_limit(cfg["window"],cfg["alpha"]):
        return upper
    if mode=="hard":
        return max(upper,cfg["budget_million"])
    if mode=="prudent":
        return max(upper,point+np.mean(errors)+cfg["guard_sd"]*np.std(errors))
    return upper
