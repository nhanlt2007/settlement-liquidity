"""Conditional cash forecasts and a state-dependent one-step Bellman improvement."""
from functools import lru_cache
import json
import numpy as np
from scipy.special import ndtr,ndtri
from v5.forecast import calendar,state_space
from v9.model import World,solve
from v11.data import ROOT,CFG

FILTER = json.loads((ROOT/'v10/results/frozen.json').read_text())['fit']['SIZE']
N = CFG['transactions_per_day']
PRICES = (400,900,1800,3200,5500)
WEIGHTS = (.5,.65,.8,.9,1.,1.1,1.25)


def conditional(size,scheduled,booked,ratio):
    """Only completed sizes and instructions available before settlement."""
    t = len(size)
    s,k = scheduled.shape[1],booked.shape[1]
    if s>4 or k>=N or len(scheduled)!=t or len(booked)!=t:
        raise ValueError('invalid instruction shape')
    f = FILTER
    out,mu,sd = state_space(size,f)
    cal = calendar(t)
    x = mu-cal@f['income']
    prior = sd**2-f['invoice']
    obs = N*f['noise']
    if k:
        residual = np.log(booked).mean(1)-cal@f['size']-x
        gain = prior/(prior+obs/k)
        x += gain*residual
        prior *= 1-gain
    # Match the first two moments as the number of remaining orders changes.
    invoice = np.log1p(np.expm1(f['invoice'])*N/(N-k))
    b = cal@f['income']+x+np.log1p(-k/N)+.5*(f['invoice']-invoice)
    c = np.sqrt(prior+invoice)
    a = out*(1-s/4)+scheduled.sum(1)-ratio*booked.sum(1)
    noise = f['pay_sd']*np.sqrt(1-s/4)
    return x,a,b,c,noise,prior


@lru_cache(None)
def quadrature(count):
    z,w = np.polynomial.hermite.hermgauss(count)
    knots = np.r_[np.arange(4)/48,1/12+np.arange(8)*11/96]
    edges = np.r_[(np.arange(65)[:,None]+knots).ravel(),65.]
    y = np.r_[0.,(edges[1:]+edges[:-1])/2,66.]
    q = np.arange(66)
    cost = q+12*np.maximum(0,y[:,None]-q)
    oracle = cost.min(1,keepdims=True)
    return np.sqrt(2)*z,w/np.sqrt(np.pi),edges,(cost-oracle)/np.maximum(1,oracle)


def curves(a,b,c,noise):
    """Loss, survival and positive-part mean. Same cost grid as V9."""
    z,w,edges,regret = quadrature(12 if noise else 1)
    loss,prob,mean = [],[],[]
    for i in range(0,len(a),96):
        sl = slice(i,i+96)
        paid = a[sl,None]+noise*z
        u = (np.log(np.maximum(paid[:,None,:]-edges[None,:,None],1e-16))
             -b[sl,None,None])/c[sl,None,None]
        tail = np.clip(ndtr(u)@w,0,1)
        mass = np.column_stack((1-tail[:,0],-np.diff(tail,axis=1),tail[:,-1]))
        loss.append(mass@regret)
        prob.append(tail[:,::12])
        mean.append((np.maximum(paid,0)*ndtr(u[:,0,:])-np.exp(b[sl,None]+c[sl,None]**2/2)
                     *ndtr(u[:,0,:]-c[sl,None]))@w)
    return np.vstack(loss),np.vstack(prob),np.concatenate(mean)


@lru_cache(None)
def continuation(price):
    world = World.fit()
    delta = solve(world,price,False,keep=True)[1]
    return world.grid,delta[:,:,0]


def inputs(params):
    x,a,b,c,noise,prior = params
    loss,p,mean = curves(a,b,c,noise)
    # Approximate next state after shortage by the conditional Gaussian mean.
    u = ndtri(np.clip(p,1e-14,1-1e-14))
    mills = np.exp(-.5*u**2)/np.sqrt(2*np.pi)/np.maximum(p,1e-14)
    scale = np.hypot(c,noise/np.exp(b))
    nxt = FILTER['rho']*(x[:,None]-(prior/scale)[:,None]*mills)
    return loss,p,mean,nxt


def options(values,price):
    loss,p,mean,nxt = values
    grid,delta = continuation(price)
    u = np.clip((nxt-grid[0])/(grid[1]-grid[0]),0,len(grid)-1)
    left = np.minimum(u.astype(int),len(grid)-2)
    t = np.arange(len(u))[:,None]%240
    marginal = (1-(u-left))*delta[t,left]+(u-left)*delta[t,left+1]
    high = (loss+price*p).argmin(1)
    return p*marginal,high


def plan(loss,penalty,high,weight):
    low = (loss+weight*penalty).argmin(1)
    return np.column_stack((low,np.repeat(np.maximum(low,high)[:,None],29,axis=1)))
