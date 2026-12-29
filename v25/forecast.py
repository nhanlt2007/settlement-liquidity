"""Offset logistic recalibration on common exceedance events from the V23 law."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit,logit
from scipy.optimize import minimize
from v13.data import CASES
from v25.cohort import FIT
from v25.signals import GROUPS

PROBES = (.03,.015,.0075,.003,.001,.0003,.0001)


def design(z,mean,scale,omit=None):
    x = (z-mean)/scale
    if omit is not None:
        x[...,GROUPS.index(omit)] = 0.
    return x


def fit(folder):
    blocks = []
    for c in CASES:
        with np.load(folder/f'{c}.npz') as f:
            p,z,y = [f[k][:len(FIT)].reshape(len(FIT)*240,-1) for k in ('p','z','y')]
        q = np.column_stack([np.minimum(65,(p>v).sum(1)) for v in PROBES])
        blocks.append((z,np.take_along_axis(p,q,axis=1),y>q))
    z,raw,hit = map(np.vstack,zip(*blocks))
    mean,scale = z.mean(0),z.std(0)
    X = np.column_stack((np.ones(len(z)),design(z,mean,scale)))
    offset = logit(np.clip(raw,1e-12,1-1e-12))
    def objective(w):
        a = offset+(X@w)[:,None]
        loss = np.sum(np.logaddexp(0,a)-hit*a)+500*(w@w)
        grad = X.T@(expit(a)-hit).sum(1)+1000*w
        return loss,grad
    result = minimize(objective,np.zeros(4),jac=True,method='L-BFGS-B')
    assert result.success
    return dict(mean=mean.tolist(),scale=scale.tolist(),weights=result.x.tolist())


def adjust(p,z,fit,omit=None):
    x = design(z,fit['mean'],fit['scale'],omit)
    w = np.asarray(fit['weights'])
    factor = np.exp(np.clip(w[0]+x@w[1:],-.5,.5))[...,None]
    return factor*p/(1-p+factor*p)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    result = fit(folder)
    print(result)
    (folder/'fit.json').write_text(json.dumps(result,allow_nan=False))
