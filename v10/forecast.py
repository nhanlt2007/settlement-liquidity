"""One-step latent volume with a separately fitted distribution of settlement offsets."""
import numpy as np
from scipy.special import ndtr
from v5.forecast import calendar, state_space
from v7.dp import forecast
from v8.model import PRIOR
from v9.model import loss_curve

VARIANTS = ['LEGACY','NET','SIZE','MIX']+[f'RIDGE{i}' for i in (1,10,100,1000)]


def mixture(z):
    """Gaussian mixture for centered log(net) - mean log(gross)."""
    z = z.ravel()[:,None]
    w = np.full(3,1/3)
    m = np.quantile(z,[.2,.5,.8])
    v = np.full(3,z.var())
    for _ in range(120):
        p = w*np.exp(-.5*(z-m)**2/v)/np.sqrt(v)
        p /= p.sum(1,keepdims=True)
        w = p.mean(0)
        m = (p*z).mean(0)/w
        v = np.maximum(1e-6,(p*(z-m)**2).mean(0)/w)
    return np.column_stack((w,m,v)).tolist()


def fit(data,n):
    features = np.stack([f[:360] for f,_ in data])
    cash = np.stack([c[:360] for _,c in data])
    size = features[:,:,0]
    net = np.log(cash[:,:,1])
    np.testing.assert_allclose(size+features[:,:,2],net,atol=1e-12,rtol=0)
    cal = calendar(360)
    def weekly(a):
        return np.linalg.lstsq(cal,a.mean(0),rcond=None)[0]
    outgoing = weekly(cash[:,:,0])
    income = weekly(net)
    offset = net-size-cal@weekly(net-size)
    pars = dict(mixture=mixture(offset))
    for name,signal in [('SIZE',size),('NET',net)]:
        center = weekly(signal)
        z = signal-cal@center
        # Estimate observation noise from the order-level sample variance.
        # NET uses only observed inflows and lagged covariances.
        cov = np.mean(z[:,1:]*z[:,:-1])
        if name=='NET':
            rho = np.mean(z[:,2:]*z[:,:-2])/cov
            latent = cov/rho
            noise = z.var()-latent
            invoice = noise
        else:
            noise = np.mean(features[:,:,1]**2)/n
            latent = z.var()-noise
            rho = cov/latent
            invoice = noise+offset.var()
        assert 0<rho<1 and min(noise,latent)>0
        pars[name] = dict(size=center.tolist(),income=income.tolist(),out=outgoing.tolist(),
                          latent=latent,noise=noise,invoice=invoice,rho=rho,
                          shock=latent*(1-rho**2),pay_sd=np.std(cash[:,:,0]-cal@outgoing))
    # Day t-1 descriptors forecast day t innovations after filtering.
    x = features[:,7:359,1:].reshape(-1,9)
    errors = np.stack([r-state_space(s,pars['SIZE'])[1] for s,r in zip(size,net)])
    y = errors[:,8:].ravel()
    pars.update(center=x.mean(0).tolist(),scale=x.std(0).tolist())
    x = (x-pars['center'])/pars['scale']
    for name in VARIANTS[4:]:
        penalty = float(name[5:])/100
        beta = np.linalg.solve(x.T@x/len(y)+penalty*np.eye(9),x.T@y/len(y))
        pars[name] = beta.tolist()
    return pars


def predict(features,pars,name):
    """Return one state, outgoing center, log receipt center, SD, outgoing SD per day."""
    size = features[:,0]
    if name=='LEGACY':
        return forecast(size,PRIOR)
    f = pars['NET' if name=='NET' else 'SIZE']
    signal = size+features[:,2] if name=='NET' else size
    a,b,c = state_space(signal,f)
    x = b-calendar(len(b))@f['income']
    if name.startswith('RIDGE'):
        b[1:] += ((features[:-1,1:]-pars['center'])/pars['scale'])@pars[name]
    return x,a,b,c,f['pay_sd']


def distribution(data,pars,name):
    """Pool consecutive 240-day paths, preserving each path's own filter history."""
    paths = [predict(f,pars,name) for f in data]
    x,a,b,c = [np.concatenate([d[k][-240:] for d in paths]) for k in range(4)]
    s = paths[0][4]
    components = [(1.,0.,0.)]
    if name=='MIX' or name.startswith('RIDGE'):
        f = pars['SIZE']
        c = np.sqrt(c**2-f['invoice']+f['noise'])
        components = pars['mixture']
    loss = np.zeros((len(x),66))
    prob = np.zeros_like(loss)
    mean = np.zeros_like(x)
    nodes,w = np.polynomial.hermite.hermgauss(24)
    paid = np.maximum(0,a[:,None]+np.sqrt(2)*s*nodes)
    for weight,shift,var in components:
        mu = b+shift
        sd = np.sqrt(c**2+var)
        l,p = loss_curve(a,mu,sd,s)
        loss += weight*l
        prob += weight*p
        z = (np.log(np.maximum(paid,1e-16))-mu[:,None])/sd[:,None]
        value = paid*ndtr(z)-np.exp(mu+.5*sd**2)[:,None]*ndtr(z-sd[:,None])
        mean += weight*(value@w)/np.sqrt(np.pi)
    return x,loss,np.clip(prob,0,1),mean


def scores(y,prob,mean):
    error = mean-y
    rps = ((prob-(y[:,None]>np.arange(66)))**2).sum(1)
    return dict(rps=rps.mean(),rmse=np.sqrt(np.mean(error**2)),sd=error.std(),bias=error.mean())
