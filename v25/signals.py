"""Synthetic event clock and strictly as-of features for V13-visible slots only."""
from dataclasses import dataclass
import numpy as np
from v12.model import lagged
from v13.model import check

CUTOFF = 0  # minutes relative to the reserve decision
GROUPS = ('reliability','order','outlay')


@dataclass(frozen=True)
class Events:
    order_time: np.ndarray
    outlay_time: np.ndarray
    outlay_confirmed: np.ndarray


def simulate_events(gross,orders,seed):
    """Exogenous synthetic queue. No cash, future values, labels or case input."""
    n = len(gross)
    if gross.shape!=(n,12) or orders.shape!=(n,3):
        raise ValueError('12 booking slots and 3 outlay slots required')
    # Independent streams ensure that appending future days preserves the prefix.
    order_rng,expense_rng,status_rng = [np.random.default_rng([250610,seed,i]) for i in (0,1,2)]
    def arrival(amount,rng):
        visible = amount>0
        congestion = 1-visible.mean(1,keepdims=True)
        lag = rng.exponential(100+210*congestion,size=amount.shape)
        # Issued 240 minutes before cutoff. Unknown future arrival is censored.
        stamp = np.ceil(lag)-240
        return np.where(visible & (stamp<=CUTOFF),stamp,np.nan)
    a = arrival(gross,order_rng)
    b = arrival(orders,expense_rng)
    confirmed = np.isfinite(b)&(status_rng.random(b.shape)<.93)
    return Events(a,b,confirmed)


def features(d,events):
    check(d)
    a,b,ok = events.order_time,events.outlay_time,events.outlay_confirmed
    if a.shape!=d['gross'].shape or b.shape!=d['orders'].shape or ok.shape!=b.shape:
        raise ValueError('mismatched event slots')
    def early(t,amount):
        seen = (amount>0)&np.isfinite(t)&(t<=CUTOFF)&(t>=-240)
        return np.where(seen,np.clip(-t/120,0,1),0.)
    # Only historical closing statistics are available for this quality score.
    quality = np.exp(-4*lagged(d['cancel'],60)-.6*lagged(d['revision'],60))
    booking = early(a,d['gross']).mean(1)
    expense = (early(b,d['orders'])*ok).mean(1)
    return np.column_stack((quality,booking,expense))


def context(d,seed):
    return features(d,simulate_events(d['gross'],d['orders'],seed))[-240:]
