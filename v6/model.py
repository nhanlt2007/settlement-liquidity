"""Risk prices at decision time. V5 forecasts and the original target stay fixed."""
import numpy as np
from v4.model import select
from v5.select import actions


def signals(prob, mean):
    # Smooth discount. Reach full strength when P(Y <= 5) is at least 20%.
    low = np.clip((1-prob[:,5])/.20,0,1)
    return np.clip((mean-19)/6,-2,2), low


def base_action(loss, prob, z, base, tilt):
    return select(loss, prob, base*np.exp(tilt*z))


def guards(loss, prob, low, price, discount, slope):
    # Bands contain 1–6, 7–12, 13–18, 19–24, 25–29 days left.
    rate = price*np.exp(-discount*low)
    if not slope:
        return np.repeat(select(loss,prob,rate)[:,None],5,axis=1)
    return np.column_stack([select(loss,prob,rate*np.exp(slope*k/2)) for k in range(-2,3)])


def plan(loss, prob, mean, params):
    z,low = signals(prob,mean)
    base = base_action(loss,prob,z,params['base'],params['tilt'])
    hi = guards(loss,prob,low,params['price'],params['discount'],params['slope'])
    return np.column_stack((base,np.maximum(base[:,None],hi)))


def reference(loss, prob, mean, v5):
    base,hi = actions(loss,prob,mean,v5)
    return np.column_stack([base]+[hi]*5)
