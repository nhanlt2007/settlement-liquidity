"""Independent simulator diagnostic. Never used in fitting, selection or validation."""
from pathlib import Path
import sys
import numpy as np
from v5.audit import write

RHO = .83
SHOCK = .06**2
NOISE = .55**2/96
STATIONARY = SHOCK/(1-RHO**2)


def variance():
    """Steady-state one-step conditional variance given past log gross observations."""
    v = STATIONARY
    for _ in range(120):
        v = SHOCK+RHO**2*v*NOISE/(v+NOISE)
    return v


def simulate(rng,n,prior):
    # Continuous VND approximation to ledger.generate, ignoring only unit rounding.
    day = rng.integers(480,720,size=(n,1))
    week = np.sin(day*2*np.pi/7)
    fee = (95+12*rng.integers(8,size=(n,2,96))+4*(day//180)[:,:,None])/10000
    cause = rng.random(fee.shape)
    multiplier = 1-fee-np.where(cause>=.989,.08,np.where(cause>=.971,.003,0))
    orders = (rng.lognormal(13.2,.55,fee.shape)*multiplier).sum(2)/1e6
    common = rng.normal(size=(n,1))
    shock = rng.normal(size=(n,2))
    outgoing = 79+4*week+rng.normal(0,2.3,size=(n,2))
    for case,v,known in [('history',prior,False),('previous_state',SHOCK,False),
                         ('outflow',prior,True),('both',SHOCK,True),('current_state',0.,False)]:
        state = np.sqrt(STATIONARY-v)*common+np.sqrt(v)*shock
        receipt = np.exp(state+.12*week)*orders
        y = np.maximum(0,(outgoing[:,:1] if known else outgoing)-receipt)
        # For two conditionally independent draws, E[(Y1-Y2)^2/2] = E[Var(Y|I)].
        mse = (y[:,0]-y[:,1])**2/2
        bins = np.minimum(66,np.ceil(y))
        rps = np.abs(bins[:,0]-bins[:,1])/2
        yield case,v,mse,rps


def main(folder):
    rng = np.random.default_rng(109901)
    totals = {}
    for _ in range(256):
        for case,v,mse,rps in simulate(rng,4096,variance()):
            totals.setdefault(case,[]).append([v,mse.mean(),rps.mean()])
    rows = []
    for case,blocks in totals.items():
        v,mse,rps = np.array(blocks).T
        rmse = np.sqrt(mse.mean())
        se = lambda x:x.std(ddof=1)/np.sqrt(len(x))
        rows.append(dict(information=case,pairs=len(mse)*4096,state_sd=np.sqrt(v[0]),rmse=rmse,
                         rmse_mc_se=se(mse)/(2*rmse),rps=rps.mean(),rps_mc_se=se(rps)))
    write(folder,'information',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
