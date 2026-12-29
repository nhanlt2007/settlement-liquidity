"""Survival on the reserve grid, mixing late-message shocks and merchant cancellations."""
from math import comb
import numpy as np
from scipy.special import ndtr
from v5.forecast import calendar,state_space
from v12.model import RATIO,N,FILTER
from v13.data import SLOTS
from v16.model import regime

Z,W = np.polynomial.hermite.hermgauss(16)
Z *= np.sqrt(2)
W /= np.sqrt(np.pi)
GRID = np.arange(66)


def forecast(d):
    # No scenario identifier or closing observation at t enters a decision at t.
    rate,var,group,shock = (v[-240:] for v in regime(d))
    size = d['size']
    out,b,c = (v[-240:] for v in state_space(size,FILTER))
    gross,orders = d['gross'][-240:],d['orders'][-240:]
    m = (gross>0).sum(1)
    s = (orders>0).sum(1)
    x = b-calendar(len(size))[-240:]@FILTER['income']
    resid = np.log(np.where(gross>0,gross,1.)).sum(1)-m*(calendar(len(size))[-240:]@FILTER['size']+x)
    prior = c**2-FILTER['invoice']
    gain = prior/(prior*m+N*FILTER['noise'])
    loc = b+gain*resid
    prior *= 1-m*gain
    pay = out*(1-s/4)+orders.sum(1)
    known = RATIO*gross.sum(1)
    squares = RATIO**2*(gross**2).sum(1)
    p = np.zeros((len(m),66))
    mass = np.zeros(len(m))

    def component(prob,r,v):
        i = np.flatnonzero(prob>0)
        if not len(i):
            return
        # Conditional on the number of disabled merchants, each revocable
        # order has cancellation probability r under uniform assignment.
        n = SLOTS-m[i]
        effective = N-m[i]-r*n
        invoice = np.log1p(np.expm1(FILTER['invoice'])*N/effective+n*r*(1-r)/effective**2)
        mu = loc[i]+np.log(effective/N)+.5*(FILTER['invoice']-invoice)
        sd = np.sqrt(prior[i]+invoice)
        center = pay[i]-(1-r)*known[i]
        spread = np.sqrt(FILTER['pay_sd']**2*(1-s[i]/4)+3*v+r*(1-r)*squares[i])
        amounts = center[:,None]+spread[:,None]*Z
        u = (np.log(np.maximum(amounts[:,None,:]-GRID[None,:,None],1e-16))-mu[:,None,None])/sd[:,None,None]
        p[i] += prob[i,None]*(ndtr(u)@W)
        mass[i] += prob[i]

    cluster = group>=.5
    # The V16 filter returns a mixture of normal and shock parameters.
    # Reverse that mixture before evaluating each conditional distribution.
    ordinary = (~cluster)&(shock>0)
    stable = ~(cluster|ordinary)
    component(stable.astype(float),rate[stable],var[stable])
    component(ordinary*(1-shock),.03,.45**2)
    component(ordinary*shock,.12,1.2**2)
    for k in range(9):
        component(cluster*comb(8,k)*.03**k*.97**(8-k),k/8,.45**2)
    assert np.allclose(mass,1) and np.all(np.diff(p,axis=1)<=1e-12)
    # Indicators known at decision time, including missing instructions.
    stress = np.clip((np.sqrt(var)-.45)/.45,0,1)
    missing = (15-m-s)/15
    return p,np.column_stack((stress,cluster,shock,missing))
