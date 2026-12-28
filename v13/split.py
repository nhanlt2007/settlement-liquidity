"""Search separate corrections for ordinary and protected days."""
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.model import pricing
from v13.data import CASES
from v13.search import trace

PRICES = (350,500,700,900,1200,1500,1800,2400)
WEIGHTS = (.5,.65,.75,.85,1.,1.1,1.25,1.4)
SLOPES = (-.6,-.3,0.,.3,.6)


def factor(mean,slope):
    return np.exp(slope*np.clip((mean-20)/10,-1.5,1.5))


def split(folder,case):
    curves = {}
    for ratio in (0.,.5,1.):
        with np.load(folder/f'{case}_{ratio}.npz') as d:
            curves[ratio] = tuple(d[f'arr_{i}'] for i in range(4))
            ctx,y = d['context'],d['y']
    actual,p = curves[1.][:2]
    for ratio,vals in curves.items():
        loss,_,mean,_ = vals
        penalty,addon = pricing(vals,ctx)
        bases = {(w,s):(loss+(w*factor(mean,s))[:,None]*penalty).argmin(1).astype(np.int16)
                 for w in WEIGHTS for s in SLOPES}
        for guard in (.5,1.):
            guards = {z:(curves[guard][0]+z*curves[guard][1]).argmin(1) for z in PRICES}
            for buffer in (0,1):
                keys = [(w,s,z) for w,s in bases for z in PRICES]
                low = np.stack([bases[w,s] for w,s,_ in keys])
                high = np.maximum(low,np.minimum(65,np.stack([guards[z] for _,_,z in keys])+buffer*addon))
                stats = trace(y,low,high,p,actual)
                for i,(w,s,z) in enumerate(keys):
                    yield dict(case=case,weight=w,price=z,buffer=buffer,ratio=ratio,guard=guard,slope=s,
                               **{k:v[i] for k,v in stats.items()})


def main(folder,out):
    rows = []
    for case in CASES:
        rows.extend(split(folder,case))
        print(case,flush=True)
    write(out,'split',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
