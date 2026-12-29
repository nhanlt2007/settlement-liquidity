"""Cross-check batched development scores with the regular chronological replay."""
import json
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES
from v17.model import base,objectives,options,simulate,safety_floor


def verify(folder,out):
    meta = json.loads((out/'frozen.json').read_text())
    for j,case in enumerate(CASES):
        with np.load(folder/f'{case}.npz') as f:
            p,y,l,m,ctx = (f[k] for k in ('p','y','loss','mean','ctx'))
        obj = objectives((l,p,m,None))
        oracle = np.minimum.reduce([q+12*np.maximum(0,y-q) for q in range(66)])
        for r in meta['models'].values():
            if 'dc' not in r:
                continue
            low = base(obj,p,r['alpha'],r['price'],.55)
            choices,w,_ = options(p,m,ctx,meta['scale'],r)
            q,s,_,_ = simulate(y,low,choices,w,r['tilt'],r['cap'],safety_floor(p,r))
            if not r['repeats']:
                assert not ((q<y)&(s>0)).any()
            cost = q+12*np.maximum(0,y-q)
            for k,d,v in [('cost','dc',cost),('regret','dr',(cost-oracle)/np.maximum(1,oracle))]:
                np.testing.assert_allclose(v.mean()-meta['reference'][case][k],r[d][j],rtol=0,atol=1e-10)
        print(case,'OK',flush=True)


if __name__=='__main__':
    verify(Path(sys.argv[1]),Path(sys.argv[2]))
