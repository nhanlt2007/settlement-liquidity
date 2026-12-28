"""Recreate synthetic batches and extract observable closed-day summaries."""
import json
from pathlib import Path
import sys
import tempfile
import numpy as np
from ledger import generate,load

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT/'settings.json').read_text())
DEV = json.loads((ROOT/'v9/results/frozen.json').read_text())['development']


def extract(batches):
    # No document annotations, future labels or simulator state.
    gross = np.array([[r[3] for r in group] for group in batches],float)
    paid = np.array([[r[4] for r in group] for group in batches],float)
    logs = np.log(gross/1e6)
    size = logs.mean(1)
    centered = logs-size[:,None]
    sd = logs.std(1,ddof=1)
    net = np.log(paid.sum(1)/1e6)
    med,q1,q3,p90 = np.quantile(centered,[.5,.25,.75,.9],axis=1)
    top = np.partition(gross,-10,axis=1)[:,-10:].sum(1)/gross.sum(1)
    return np.column_stack((size,sd,net-size,med,q3-q1,p90,top,
        np.mean(centered**3,axis=1),np.mean(paid/gross,axis=1),
        np.mean(paid/gross<.97,axis=1)))


def path(seed):
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp)/'input.sqlite'
        generate(db,dict(CFG,seed=seed))
        days,cash,batches,labels = load(db)
    return days,cash,batches,labels,extract(batches)


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for seed in DEV:
        dest = folder/f'dev{seed}.npz'
        if dest.exists():
            continue
        print(seed,flush=True)
        _,cash,_,_,features = path(seed)
        np.savez(dest,features=features,cash=cash/1e6)


if __name__=='__main__':
    main(Path(sys.argv[1]))
