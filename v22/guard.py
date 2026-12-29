"""Second, disjoint study. Pool rare-tail adjustments and tighten repeat protection."""
from functools import lru_cache
import numpy as np
from v21.model import GUARD,bellman
from v22.model import adjust,load,inputs,predict,decide

TEST = range(222001,222321)
METHODS = ('MSE','MSE_INFO','V21','V22','V22G')


def pooled(p,x):
    # Partial shrinkage of the log correction, retaining more for cancellations.
    slopes = np.array(load()['slopes'])*np.array([.25,.25,.65,.25,.25,.25])
    return adjust(p,x,slopes)


@lru_cache(None)
def policy():
    # Remaining days 1-10, 11-20, 21-29. One cap for all four demand bands.
    limits = np.array([[GUARD.index(t) for t in
                        ((2e-6,4e-6,4e-6) if g in (3,5) else (4e-6,9e-6,9e-6))]
                       for g in range(6)])
    return bellman(load()['stats'],.38,25000,limits=np.repeat(limits,4,axis=0))[0]


def guarded(d,y):
    for row in predict(d,y):
        if row[0] in ('V21','V22'):
            yield row
    p,x = inputs(d)
    yield 'V22G',*next(decide(pooled(p,x),x,y,policy()[None]))
