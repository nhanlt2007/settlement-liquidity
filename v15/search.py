"""Search a common causal policy across all scenarios on 75 development paths."""
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v13.data import ROOT, CASES
from v14.search import trace
from v15.model import objectives,base,guard,DEV

TAILS = (5e-6,1e-5,2e-5,3e-5,4e-5,5e-5,6e-5,8e-5,.0001,.00015,.0002,.0003)
PRICES = (50,70,90,100,110,120,130,140,150,165,180,200,230,260,300)
ALPHAS = (0.,.25,.5,.7,.85,.95,1.)


def references():
    with (ROOT/'v14/results/benchmark.csv').open() as f:
        rows = list(csv.DictReader(f))
    for c in CASES:
        with (ROOT/f'v14/results/test/{c}/by_seed.csv').open() as f:
            for r in csv.DictReader(f):
                if r['method']=='MSE':
                    rows.append(dict(seed=r['seed'],case=c,cost=r['cost'],regret=r['regret']))
    assert sorted((int(r['seed']),r['case']) for r in rows)==sorted((s,c) for s in DEV for c in CASES)
    return rows


def sweep(job):
    folder,case = job
    with np.load(folder/f'{case}.npz') as f:
        loss,p,y,mean = f['loss'],f['p'],f['y'],f['mean']
    obj = objectives((loss,p,mean,None))
    guards = np.array([guard(p,z) for z in TAILS],dtype=np.int16)
    rows = []
    for a in ALPHAS:
        for slope in (0.,.55):
            lows = np.array([base(obj,p,a,w,slope) for w in PRICES],dtype=np.int16)
            for j in range(0,len(PRICES),5):
                low = np.repeat(lows[j:j+5],len(TAILS),axis=0)
                high = np.maximum(low,np.tile(guards,(5,1)))
                stats = trace(y,low,high,p,loss)
                for i in range(len(low)):
                    rows.append(dict(case=case,alpha=a,price=PRICES[j+i//len(TAILS)],slope=slope,
                                     tail=TAILS[i%len(TAILS)],**{k:v[i] for k,v in stats.items()}))
    return rows


def main(folder,out):
    write(out,'benchmark',references())
    rows = []
    with ProcessPoolExecutor(2) as pool:
        for part in pool.map(sweep,[(folder,c) for c in CASES]):
            print(part[0]['case'],flush=True)
            rows.extend(part)
    write(out,'search',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
