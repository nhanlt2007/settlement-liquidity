"""Second family with the same tail budget at every level of demand."""
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES
from v13.model import pricing
from v14.model import objectives, mix
from v14.search import trace

WEIGHTS = (.20,.25,.30,.35,.40,.45,.5,.55,.60,.65,.7,.8,.9,1.)
TAILS = (1e-5,2e-5,3e-5,4e-5,5e-5,6e-5,8e-5,.0001,.000125,.00015,.0002,.0003,.0004,.0005)


def sweep(folder,case):
    def read(r):
        with np.load(folder/f'{case}_{r}.npz') as f:
            return tuple(f[f'arr_{i}'] for i in range(4)),f['context'],f['y']
    full,ctx,y = read(1.)
    loss,p = full[:2]
    guards = {z:np.minimum(65,(p>z).sum(1)) for z in TAILS}
    for ratio in (.5,1.):
        values = read(ratio)[0]
        penalty,addon = pricing(values,ctx)
        obj = objectives(values)
        for alpha in (.5,.8,.95,1.):
            bases = {w:(mix(obj,alpha)+w*penalty).argmin(1) for w in WEIGHTS}
            for buf in (0,1):
                specs = [(w,z) for w in WEIGHTS for z in TAILS]
                low = np.stack([bases[w] for w,_ in specs]).astype(np.int16)
                high = np.maximum(low,np.minimum(65,np.stack([guards[z] for _,z in specs])+buf*addon))
                stats = trace(y,low,high,p,loss)
                for i,(w,z) in enumerate(specs):
                    yield dict(case=case,ratio=ratio,alpha=alpha,weight=w,tail=z,buffer=buf,
                               **{k:v[i] for k,v in stats.items()})


if __name__=='__main__':
    rows = []
    for case in CASES:
        rows.extend(sweep(Path(sys.argv[1]),case))
        print(case,flush=True)
    write(Path(sys.argv[2]),'tail',rows)
