"""Reduce the HYBRID protection increment using only pre-decision information."""
import json
import numpy as np
from v13.data import ROOT
from v18.model import policy,load as old_load,replay
from v19.forecast import inputs
from v19.model import policy as prior_policy,load as prior_load

REGIMES = ('stable','noisy','cluster','transition','delayed','offline')
CELLS = len(REGIMES)*2*3*3


def load():
    return json.loads((ROOT/'v20/results/frozen.json').read_text())


def hybrid(p,x):
    low,normal,late,_ = policy(p,x,old_load()['models']['BEST'])
    return low,np.maximum(low,normal),np.maximum(low,late)


def classify(p,x,low,guard,late):
    stress,cluster,shock,missing = x.T
    regime = np.select([missing==1,cluster>.5,shock>.1,stress>.5,missing>=.33],
                       [5,2,3,1,4],0)
    # Predicted probability after releasing one million, before seeing y.
    risk = p[np.arange(len(p)),np.maximum(0,guard-1)]
    band = np.searchsorted([2.5e-5,6e-5],risk)
    return regime*18+9*np.asarray(late,dtype=int)+3*band+np.searchsorted([28,35],low)


def reduce_extra(low,guard,cut):
    return low+((guard-low)*(100-cut)+50)//100


def plans(p,x):
    low,normal,late = hybrid(p,x)
    c0 = classify(p,x,low,normal,False)
    c1 = classify(p,x,low,late,True)
    return low,normal,late,c0,c1


def apply(plan,r):
    low,normal,late,c0,c1 = plan
    cuts = np.array(r['cuts'],int)
    return low,reduce_extra(low,normal,cuts[c0]),reduce_extra(low,late,cuts[c1])


def predict(d,y,frozen):
    p,x = inputs(d)
    plan = plans(p,x)
    old = prior_policy(p,x,prior_load()['models']['V19'])[:3]
    for name in ('V19','HYBRID',*frozen['models']):
        if name=='V19':
            low,normal,late = old
        elif name=='HYBRID':
            low,normal,late = plan[:3]
        else:
            low,normal,late = apply(plan,frozen['models'][name])
        q,n = replay(y,low,normal,late)
        cell = np.where(n>0,np.where(n<=5,plan[4],plan[3]),-1)
        original = np.where(n>0,np.where(n<=5,plan[2],plan[1]),low)
        if name=='V19':
            original = q
            cell[:] = -1
        cut = np.zeros(len(q),int)
        if name in frozen['models']:
            cut = np.where(n>0,np.array(frozen['models'][name]['cuts'])[cell],0)
        risk = np.where(n>0,p[np.arange(len(q)),q],0.)
        yield name,low,q,(n,original,cell,cut,risk)
