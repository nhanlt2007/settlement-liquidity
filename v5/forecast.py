"""Estimate the latent volume from completed daily batches, then propagate one day.
No access to simulator state, seeds, transaction labels or current-day receipts."""
import numpy as np
from scipy.special import ndtr


def calendar(n):
    phase=np.arange(n)*(2*np.pi/7)
    return np.column_stack((np.ones(n),np.sin(phase),np.cos(phase)))


def fit(dataset):
    """Estimate weekly means, latent persistence and innovation variances by moments."""
    x=np.vstack([u[0][:360] for u in dataset])
    c=np.stack([u[1][:360] for u in dataset])
    cal=calendar(x.shape[1])
    def weekly(z):
        return np.linalg.lstsq(cal,z.mean(0),rcond=None)[0]
    size=weekly(x)
    outgoing=weekly(c[:,:,0])
    income=weekly(np.log(c[:,:,1]))
    resid=x-cal@size
    var=float(np.mean(resid**2))
    ac1=float(np.mean(resid[:,1:]*resid[:,:-1]))
    ac2=float(np.mean(resid[:,2:]*resid[:,:-2]))
    rho=float(np.clip(ac2/ac1,.05,.985))
    latent=float(np.clip(ac1/rho,.1*var,.99*var))
    logvar=np.var(np.log(c[:,:,1])-cal@income)
    return dict(size=size.tolist(),out=outgoing.tolist(),income=income.tolist(),rho=rho,
                latent=latent,noise=var-latent,shock=latent*(1-rho**2),
                invoice=max(float(logvar-latent),.0001),
                pay_sd=float(np.std(c[:,:,0]-cal@outgoing)))


def state_space(size,fit):
    """Predict ahead before updating with today's signal. The first day is Monday."""
    cal=calendar(len(size))
    residuals=size-cal@fit['size']
    pred=np.empty(len(size))
    variance=np.empty(len(size))
    state=0.
    var=fit['latent']
    for t,signal in enumerate(residuals):
        pred[t]=state
        variance[t]=var
        gain=var/(var+fit['noise'])
        state=fit['rho']*(state+gain*(signal-state))
        var=fit['rho']**2*(1-gain)*var+fit['shock']
    return cal@fit['out'],cal@fit['income']+pred,np.sqrt(variance+fit['invoice'])


def forward(size,fit):
    """Pooled direct log-size AR(4), from the V4 prior."""
    from v4.model import inputs
    x=inputs(size)
    return x[:,:3]@fit['outflow'],x@fit['income'],np.full(len(x),fit['log_sd'])


def distribution(size,pars,mix,known=None,lag=0.):
    """Forecast (outflow minus known receipts, log future receipts, log sd, outflow sd)."""
    a,b,c=state_space(size,pars['filter'])
    u,v,w=forward(size,pars['linear'])
    out=mix*a+(1-mix)*u
    mu=mix*b+(1-mix)*v
    sd=np.hypot(mix*c+(1-mix)*w, np.sqrt(mix*(1-mix))*(b-v))
    if lag:
        # Separate timing scenario: fraction of each prior batch known to be
        # payable today, not an early observation of today's ledger.
        assert known is not None and 0<lag<1
        out=out-np.r_[0.,lag*known[:-1]]
        mu=mu+np.log1p(-lag)
    return out,mu,sd,pars['filter']['pay_sd']


def curves(out,mu,sd,pay_sd):
    """Integer-action loss relative to q=0, survival and conditional mean.
    Condition on outgoing noise and integrate over the lognormal inflow.
    Each 1M cell is split where the oracle's cheapest action changes."""
    nodes,weights=np.polynomial.hermite.hermgauss(16)
    weights/=np.sqrt(np.pi)
    fractions=np.array([0.,1/48,2/48,3/48,1/12,.3125,.5416666667,.7708333333])
    edges=np.r_[(np.arange(65)[:,None]+fractions).ravel(),65.]
    mid=(edges[1:]+edges[:-1])/2
    oracle=np.maximum(1,np.minimum(np.ceil(mid),np.floor(mid)+12*(mid%1)))
    loss=[];prob=[];mean=[]
    for i in range(0,len(mu),128):
        j=slice(i,i+128)
        paid=out[j,None]+np.sqrt(2)*pay_sd*nodes
        z=(np.log(np.maximum(paid[:,None,:]-edges[None,:,None],1e-16))-mu[j,None,None])/sd[j,None,None]
        p=ndtr(z)@weights
        # E[(a-X)+] for lognormal X. Avoid clipping the mean before integrating.
        mean.append((np.maximum(paid,0)*ndtr(z[:,0,:])-np.exp(mu[j,None]+sd[j,None]**2/2)
                     *ndtr(z[:,0,:]-sd[j,None]))@weights)
        mass=(p[:,:-1]-p[:,1:])/oracle
        tail=p[:,-1:]/65
        denom=1-p[:,:1]+mass.sum(axis=1,keepdims=True)+tail
        units=mass.reshape(len(p),65,-1)
        total=units.sum(2)
        above=np.cumsum(total[:,::-1],axis=1)[:,::-1]-total+tail
        intra=(units*(mid%1).reshape(65,-1)).sum(2)
        loss.append(np.column_stack([np.zeros(len(p)),np.cumsum(denom-12*(above+intra),axis=1)]))
        prob.append(p[:,::8])
    return np.vstack(loss),np.vstack(prob),np.concatenate(mean)
