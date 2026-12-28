"""Filter imperfect messages and price a repeat shortage on a discrete reserve grid."""
import json
import numpy as np
from scipy.special import ndtr,ndtri
from v5.forecast import calendar,state_space
from v11.model import FILTER,N,options,plan,quadrature
from v12.data import ROOT,SLOTS

V11 = json.loads((ROOT/'v11/results/frozen.json').read_text())
RATIO = V11['ratio']


def lagged(values,n):
    idx = np.arange(len(values))
    sums = np.r_[0.,np.cumsum(values)]
    return (sums[idx]-sums[np.maximum(0,idx-n)])/np.maximum(1,np.minimum(idx,n))


def reliability(d):
    # Adapt faster when late-message frequency jumps relative to recent history.
    delay = np.mean(d['gross']==0,1)
    fast = (delay-lagged(delay,42)>.17)|(lagged(d['cancel'],5)>lagged(d['cancel'],42)+.035)
    def estimate(z):
        return np.where(fast,.8*lagged(z,5)+.2*lagged(z,42),lagged(z,42))
    return np.clip(estimate(d['cancel']),0,1),np.maximum(0,estimate(d['revision']))


def signals(d,k):
    g = d['gross'][:,:k]
    count = (g>0).sum(1)
    u = d['orders']
    logs = np.log(np.where(g>0,g,1.)).sum(1)/np.maximum(1,count)
    return np.column_stack((g.sum(1),logs,count,u.sum(1),(u>0).sum(1),
                            np.mean(d['gross']==0,1),*reliability(d)))


def forecast(d,k,adapt=True):
    """Posterior for unknown orders plus uncertainty of the closing corrections."""
    f = FILTER
    size = d['size']
    gross = d['gross'][:,:k]
    amount,logs,m,known,s,_,p,rev = signals(d,k).T
    if not adapt:
        p = np.zeros_like(p)
        rev = np.zeros_like(rev)
    a,b,c = state_space(size,f)
    cal = calendar(len(size))
    x = b-cal@f['income']
    prior = c**2-f['invoice']
    gain = prior*m/(prior*m+N*f['noise'])
    x += gain*(logs-cal@f['size']-x)
    prior *= 1-gain
    # Among unseen orders, only the first SLOTS-m can be reversed.
    unknown = SLOTS-m
    effective = N-m-p*unknown
    invoice = np.log1p(np.expm1(f['invoice'])*N/effective +
                       unknown*p*(1-p)/effective**2)
    b = cal@f['income']+x+np.log(effective/N)+.5*(f['invoice']-invoice)
    c = np.sqrt(prior+invoice)
    a = a*(1-s/4)+known-RATIO*(1-p)*amount
    noise = np.sqrt(f['pay_sd']**2*(1-s/4)+3*rev+
                    p*(1-p)*RATIO**2*(gross**2).sum(1))
    return np.column_stack((x,a,b,c,noise,prior))


def inputs(params):
    x,a,b,c,noise,prior = params.T
    z,w,edges,regret = quadrature(12)
    loss,prob,mean = [],[],[]
    for i in range(0,len(a),96):
        sl = slice(i,i+96)
        paid = a[sl,None]+noise[sl,None]*z
        u = (np.log(np.maximum(paid[:,None,:]-edges[None,:,None],1e-16))
             -b[sl,None,None])/c[sl,None,None]
        tail = np.clip(ndtr(u)@w,0,1)
        mass = np.column_stack((1-tail[:,0],-np.diff(tail,axis=1),tail[:,-1]))
        loss.append(mass@regret)
        prob.append(tail[:,::12])
        mean.append((np.maximum(paid,0)*ndtr(u[:,0,:])-np.exp(b[sl,None]+c[sl,None]**2/2)
                     *ndtr(u[:,0,:]-c[sl,None]))@w)
    p = np.vstack(prob)
    u = ndtri(np.clip(p,1e-14,1-1e-14))
    mills = np.exp(-.5*u**2)/np.sqrt(2*np.pi)/np.maximum(p,1e-14)
    scale = np.hypot(c,noise/np.exp(b))
    nxt = FILTER['rho']*(x[:,None]-(prior/scale)[:,None]*mills)
    return np.vstack(loss),p,np.concatenate(mean),nxt


def reserve(values,weight,tail,cache=None):
    penalty,high = options(values,1800) if cache is None else cache
    if tail:
        # Require model P(Y>q) <= tail while within 29 days of a miss.
        high = np.maximum(high,np.minimum(65,(values[1]>tail).sum(1)))
    return plan(values[0],penalty,high,weight)
