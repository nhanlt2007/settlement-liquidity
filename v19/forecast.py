"""MOMENT survival with the same state indicators as V18 BEST."""
import numpy as np
from scipy.special import ndtr
from v11.model import quadrature
from v16.model import forecast as moment,regime


def inputs(d):
    pars,_ = moment(d)
    _,center,mu,sd,noise,_ = pars.T
    z,w,edges,_ = quadrature(12)
    paid = center[:,None]+noise[:,None]*z
    u = (np.log(np.maximum(paid[:,None,:]-edges[None,::12,None],1e-16))
         -mu[:,None,None])/sd[:,None,None]
    p = np.clip(ndtr(u)@w,0,1)
    _,var,group,shock = (a[-240:] for a in regime(d))
    stress = np.clip((np.sqrt(var)-.45)/.45,0,1)
    n = (d['gross'][-240:]>0).sum(1)+(d['orders'][-240:]>0).sum(1)
    return p,np.column_stack((stress,group>=.5,shock,(15-n)/15))
