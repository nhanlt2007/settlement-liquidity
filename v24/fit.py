"""Estimate transitions and expected envelopes on the first V23 cohort."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES
from v21.model import encode,GROUPS
from v23.model import expected
from v24.cohort import FIT
from v24.model import stage,envelope,BETAS


def one(sample):
    loss = expected(sample)
    return [envelope(sample,stage(loss,b)) for b in BETAS]


def fit(folder):
    trans = np.zeros((GROUPS,GROUPS),int)
    storage = [[] for _ in range(GROUPS)]
    for c in CASES:
        with np.load(folder/f'{c}.npz') as f:
            p = f['p'][:len(FIT)].reshape(-1,66)
            x = f['x'][:len(FIT)].reshape(-1,4)
        g,_,_ = encode(p,x)
        group = g.reshape(-1,240)
        np.add.at(trans,(group[:,:-1].ravel(),group[:,1:].ravel()),1)
        for i in range(GROUPS):
            storage[i].append(p[g==i])
    assert trans.sum()==len(FIT)*len(CASES)*239 and trans.sum(1).min()>0
    rng = np.random.default_rng(240421)
    samples = []
    for arrays in storage:
        p = np.vstack(arrays)
        samples.append(p[rng.choice(len(p),min(len(p),1600),replace=False)])
    with ProcessPoolExecutor(3) as pool:
        curves = np.array(list(pool.map(one,samples))).transpose(1,0,2)
    stats = dict(transition=(trans/trans.sum(1,keepdims=True)).tolist(),
                 curves=curves.tolist(),counts=trans.sum(1).tolist(),samples=list(map(len,samples)))
    (folder/'fit.json').write_text(json.dumps(stats,allow_nan=False))


if __name__=='__main__':
    fit(Path(sys.argv[1]))
