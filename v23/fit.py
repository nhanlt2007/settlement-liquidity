"""Estimate conditional decision costs and transitions using only the fit cohort."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES
from v21.model import GROUPS
from v23.cache import FIT
from v23.model import options,expected


def fit(job):
    folder,c = job
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = f['p'],f['x'],f['y']
    group,q,_ = options(p,x)
    np.savez(folder/f'plan_{c}.npz',group=group,q=q,y=y,p=p)
    n = len(FIT)*240
    g = group[:n].reshape(-1,240)
    a = np.bincount((GROUPS*g[:,:-1]+g[:,1:]).ravel(),minlength=GROUPS**2)
    sums = np.zeros((3,GROUPS,q.shape[1]))
    for i in range(0,n,4096):
        sl = slice(i,min(i+4096,n))
        loss = expected(p[sl])
        for j,v in enumerate((loss[:,:66],loss[:,66:],p[sl])):
            np.add.at(sums[j],group[sl],np.take_along_axis(v,q[sl],axis=1))
    return a.reshape(GROUPS,GROUPS),sums,np.bincount(group[:n],minlength=GROUPS)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    with ProcessPoolExecutor(3) as pool:
        chunks = list(pool.map(fit,[(folder,c) for c in CASES]))
    trans,sums,count = (sum(items) for items in zip(*chunks))
    assert count.min()>0 and trans.sum()==len(FIT)*239*len(CASES)
    stats = dict(transition=(trans/trans.sum(1,keepdims=True)).tolist(),
                 **dict(zip(('cost','regret','prob'),(sums/count[:,None]).tolist())))
    (folder/'fit.json').write_text(json.dumps(dict(stats=stats),allow_nan=False))
