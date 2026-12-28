"""Save private development inputs for the counterfactual MSE reference."""
from pathlib import Path
import sys
import numpy as np
from ledger import cash_target,replay
from checks.replicate import Skip
from v3.paths import initialize
from v11.data import DEV,CFG,sample
from v11.benchmark import mse


def main(folder):
    initialize()
    folder.mkdir(exist_ok=True,parents=True)
    for seed in DEV:
        print(seed,flush=True)
        days,cash,paid,batches,labels,features,orders,gross = sample(seed)
        verified = replay(batches,labels,480,'base',CFG,Skip())[0][True]
        y = cash_target(paid,480,'base')
        _,q = mse(days,verified,y)
        np.savez(folder/f'dev{seed}.npz',cash=cash,paid=paid,features=features,
                 orders=orders,gross=gross,mse=q)


if __name__=='__main__':
    main(Path(sys.argv[1]))
