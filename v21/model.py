"""Joint finite-horizon controller over a discretized predictive distribution."""
from functools import lru_cache
import json
import numpy as np
from v13.data import ROOT
from v19.forecast import inputs
from v20.confirm import guarded
from v20.model import predict as previous, load as legacy

BASE = [.001, .002, .003, .004, .005, .006, .0075, .009, .011, .014,
        .018, .024, .032, .05, 1/12, .12]
GUARD = [1e-7, 3e-7, 7e-7, 1e-6, 2e-6, 4e-6, 6e-6, 9e-6, 1.3e-5,
         2e-5, 3e-5, 5e-5, 8e-5, .00015, .0003, .0006, .001]
TAU = BASE + GUARD
GROUPS = 24
STEPS = 240


def encode(p,x):
    stress,cluster,shock,missing = x.T
    regime = np.select([missing==1,cluster>.5,shock>.1,stress>.5,missing>=.33],
                       [5,2,3,1,4],0)
    # Midpoint conditional mean, accounting for mass at zero and beyond 65.
    point = np.trapezoid(p,axis=1)+p[:,-1]
    group = 4*regime+np.searchsorted([10,16,22],point)
    options = np.column_stack([np.minimum(65,(p>tau).sum(1)) for tau in TAU])
    return group,options.astype(np.int16),point


def bellman(stats,beta,penalty,horizon=STEPS,limits=None):
    """Minimize the expected joint loss on the aggregated Markov model."""
    transition,cost,regret,prob = (np.asarray(stats[k]) for k in
                                   ('transition','cost','regret','prob'))
    stage = (1-beta)*cost+beta*23*regret
    value = np.zeros((len(cost),30))
    action = np.empty((horizon,len(cost),30),np.uint8)
    for t in reversed(range(horizon)):
        future = transition@value
        stay = future[:,np.maximum(0,np.arange(30)-1)]
        price = future[:,29:30]-stay
        price[:,1:] += penalty
        for states,a,b in ((slice(0,1),0,len(BASE)),(slice(1,30),len(BASE),len(TAU))):
            loss = stage[:,None,a:b]+price[:,states,None]*prob[:,None,a:b]
            if a and limits is not None:
                cap = np.asarray(limits)[:,np.arange(29)//10]
                loss = np.where(np.arange(b-a)>cap[:,:,None],np.inf,loss)
            action[t,:,states] = a+loss.argmin(-1)
            value[:,states] = stay[:,states]+loss.min(-1)
    return action,value


def simulate(y,group,options,actions):
    """Simulate all controllers and all seeds, observing a close after choosing q."""
    paths,days = y.shape
    row = np.arange(paths)[:,None]*days
    col = np.arange(len(actions))
    n = np.zeros((paths,len(actions)),int)
    for t in range(days):
        i = row+t
        index = actions[col,t,group[i],n]
        q = options[i,index]
        yield t,q,n
        n = np.where(y[:,t,None]>q,29,np.maximum(0,n-1))


@lru_cache(None)
def load():
    return json.loads((ROOT/'v21/results/frozen.json').read_text())


@lru_cache(None)
def controllers():
    f = load()
    return np.stack([bellman(f['stats'],**spec)[0] for spec in f['models'].values()])


def predict(d,y):
    p,x = inputs(d)
    group,options,point = encode(p,x)
    for name,low,q,diag in previous(d,y,guarded(legacy())):
        if name!='V19':
            yield name,low,q,diag[0],point
    table = controllers()
    path = list(simulate(y[None],group,options,table))
    for k,name in enumerate(load()['models']):
        low = options[np.arange(len(y)),table[k,np.arange(len(y)),group,0]]
        yield name,low,np.array([q[0,k] for _,q,_ in path]),np.array([n[0,k] for _,_,n in path]),point
