"""Separate scenario with day-ahead payment instructions and binding gross orders."""
import numpy as np
from v10.data import path,DEV,CFG,ROOT

COUNTS = (0,2,4,6,8,12,16,24,32,48)


def instructions(seed,n):
    # Four independent tranches. Generate them before generating any settlements.
    rng = np.random.default_rng([110394,seed])
    cycle = 79+4*np.sin(np.arange(n)*2*np.pi/7)
    return cycle[:,None]/4+rng.normal(0,2.3/2,(n,4))


def disclose(batches):
    # Counterfactual timing only. The first k slots were booked at t-1.
    # Gross amounts only, no paid amounts, reconciliation labels or sorting.
    return np.array([[r[3] for r in group[:max(COUNTS)]] for group in batches])/1e6


def sample(seed):
    orders = instructions(seed,CFG['days'])
    days,cash,batches,labels,features = path(seed)
    paid = cash.copy()
    paid[:,0] = (orders.sum(1)*1e6).astype(np.int64)
    return days,cash,paid,batches,labels,features,orders,disclose(batches)
