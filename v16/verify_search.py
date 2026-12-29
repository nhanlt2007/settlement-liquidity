"""Check development selection with the full countdown, including repeats and resets."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v13.data import CASES
from v16.model import plan,DEV


def main(folder,out):
    models = json.loads((out/'frozen.json').read_text())['models']
    with (out/'benchmark.csv').open() as f:
        refs = list(csv.DictReader(f))
    for j,case in enumerate(CASES):
        with np.load(folder/f'{case}.npz') as f:
            y,p,mean,loss,ctx = (f[k] for k in ('y','p','mean','loss','ctx'))
        oracle = (np.arange(66)+12*np.maximum(y[:,:,None]-np.arange(66),0)).min(2)
        for name,r in models.items():
            if name=='FLAT':
                continue
            table,_ = plan((loss,p,mean,None),ctx,r)
            q = np.empty_like(y)
            state = np.zeros(len(DEV),int)
            for i in range(240):
                q[:,i] = table[np.arange(len(DEV))*240+i,state]
                miss = q[:,i]<y[:,i]
                assert not (miss & (state>0)).any()
                state = np.where(miss,29,np.maximum(0,state-1))
            cost = q+12*np.maximum(0,y-q)
            regret = (cost-oracle)/np.maximum(1,oracle)
            for k,d,v in [('cost','dc',cost),('regret','dr',regret)]:
                ref = np.mean([float(row[k]) for row in refs if row['case']==case])
                np.testing.assert_allclose(v.mean()-ref,r[d][j],atol=1e-10,rtol=0.)
        print(case,'OK',flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
