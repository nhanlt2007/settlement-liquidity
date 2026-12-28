"""Synthetic day-ahead messages, separate closing corrections and settlement labels."""
from pathlib import Path
import sys
import numpy as np
from v11.data import DEV,ROOT,sample

# Cancellation probability per booking, revision SD per tranche (millions),
# probability of late documentation per advance message.
CASES = dict(clean=(0.,0.,0.),mild=(.01,.20,.05),standard=(.03,.45,.15),
             severe=(.08,.90,.30),shift=(.03,.45,.15))
SLOTS = 32


def source(seed):
    days,_,cash,batches,labels,features,orders,gross = sample(seed)
    paid = np.array([[r[4] for r in batch[:SLOTS]] for batch in batches])
    return days,batches,labels,dict(cash=cash,size=features[:,0],orders=orders,
                                   gross=gross[:,:SLOTS],paid=paid)


def scenario(data,seed,case):
    rng = np.random.default_rng([120614,seed])
    n = len(data['size'])
    rates = np.tile(CASES[case],(n,1))
    if case=='shift':
        for i in (500,580,660):
            rates[i:i+24] = (.12,1.2,.45)
    cancel,change,delay = rates.T
    revoked = rng.random((n,SLOTS))<cancel[:,None]
    revision = rng.normal(size=(n,3))*change[:,None]
    unavailable = rng.random((n,SLOTS+3))<delay[:,None]
    gross = np.where(unavailable[:,:SLOTS],0.,data['gross'])
    orders = np.where(unavailable[:,SLOTS:],0.,data['orders'][:,:3])
    # Compensating debits at close. The verified pre-reversal ledger stays intact.
    net = data['cash'][:,1]-(revoked*data['paid']).sum(1)
    out = data['cash'][:,0]+np.rint(revision.sum(1)*1e6).astype(np.int64)
    target = np.maximum(0,out-net)/1e6
    return dict(size=data['size'],orders=orders,gross=gross,cancel=revoked.mean(1),
                revision=(revision**2).mean(1)),target


def main(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for seed in DEV:
        print(seed,flush=True)
        np.savez(folder/f'dev{seed}.npz',**source(seed)[3])


if __name__=='__main__':
    main(Path(sys.argv[1]))
