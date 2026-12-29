"""Fit transitions and conditional costs on archived paths only."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import json
import sys
import numpy as np
from v5.audit import write
from v13.data import CASES, ROOT
from v20.search import benchmark as prior, DEV as OLD
from v21.cache import DEV
from v21.model import encode, bellman, simulate, GROUPS, TAU

GRID = [dict(beta=b,penalty=l) for b in (0,.08,.20,.35,.5)
        for l in (2000,6000,12000,20000,30000,45000,65000,90000,130000,180000,
                  260000,400000,700000,1200000,3000000,10000000)]


def benchmark():
    totals = prior()
    for sample in ('test','confirm'):
        with (ROOT/f'v20/results/{sample}/summary.csv').open() as f:
            for r in csv.DictReader(f):
                if r['method']=='MSE' and r['case'] in CASES:
                    for k in ('cost','regret'):
                        totals[r['case']][k] += float(r[k])*240/len(OLD)
    return {c:{k:v*len(OLD)/len(DEV) for k,v in d.items()} for c,d in totals.items()}


def fit(job):
    folder,c = job
    with np.load(folder/f'{c}.npz') as f:
        p,x,y = f['p'],f['x'],f['y']
    group,q,_ = encode(p,x)
    g = group.reshape(y.shape)
    a = np.bincount((GROUPS*g[:,:-1]+g[:,1:]).ravel(),minlength=GROUPS**2)
    transition = a.reshape(GROUPS,GROUPS)
    # Conditional loss table using midpoint integration, with a final overflow bin.
    z = np.r_[0.,np.arange(65)+.5,66.][:,None]
    cost = np.arange(66)+12*np.maximum(0,z-np.arange(66))
    oracle = cost.min(1,keepdims=True)
    matrix = np.column_stack((cost,(cost-oracle)/np.maximum(1,oracle)))
    sums = np.zeros((3,GROUPS,len(TAU)))
    for i in range(0,len(p),5000):
        sl = slice(i,i+5000)
        masses = -np.diff(p[sl],axis=1,prepend=1.,append=0.)
        expected = masses@matrix
        for j,v in enumerate((expected[:,:66],expected[:,66:],p[sl])):
            np.add.at(sums[j],group[sl],np.take_along_axis(v,q[sl],axis=1))
    np.savez(folder/f'plan_{c}.npz',group=group,q=q,y=y)
    return transition,sums,np.bincount(group,minlength=GROUPS)


def evaluate(job):
    folder,c,ref = job
    tables = np.load(folder/'actions.npy')
    with np.load(folder/f'plan_{c}.npz') as f:
        group,options,y = f['group'],f['q'],f['y']
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    sums = np.zeros((5,len(tables)))
    for t,q,n in simulate(y,group,options,tables):
        z = y[:,t,None]
        cost = q+12*np.maximum(z-q,0)
        v = oracle[:,t,None]
        sums += np.array([a.sum(0) for a in (cost,(cost-v)/np.maximum(1,v),
                                              (z>q)&(n>0),z>q,n>0)])
    rows = []
    for i,(cost,regret,repeats,misses,guards) in enumerate(sums.T):
        rows.append(dict(case=c,id=i,**GRID[i],cost=cost/y.size,regret=regret/y.size,
                         dc=cost/y.size/ref['cost']-1,dr=regret/y.size/ref['regret']-1,
                         repeats=int(repeats),misses=int(misses),guards=int(guards)))
    return rows


def main(folder,out):
    with ProcessPoolExecutor(3) as pool:
        chunks = list(pool.map(fit,[(folder,c) for c in CASES]))
        trans,sums,count = (sum(items) for items in zip(*chunks))
        assert count.min()>0 and trans.sum()==len(DEV)*239*len(CASES)
        stats = dict(transition=(trans/trans.sum(1,keepdims=True)).tolist(),
                     **dict(zip(('cost','regret','prob'),(sums/count[:,None]).tolist())))
        np.save(folder/'actions.npy',np.stack([bellman(stats,**r)[0] for r in GRID]))
        refs = benchmark()
        rows = list(pool.map(evaluate,[(folder,c,refs[c]) for c in CASES]))
    write(out,'search',sum(rows,[]))
    ranks = []
    for i,trial in enumerate(zip(*rows)):
        worst = [max(r['dc'],r['dr']) for r in trial]
        ranks.append(dict(id=i,**GRID[i],passes=sum(v<0 and not r['repeats'] for v,r in zip(worst,trial)),
                          repeats=sum(r['repeats'] for r in trial),worst=max(worst),
                          mean=float(np.mean(worst))))
    write(out,'ranking',ranks)
    def pick(group):
        return min(group,key=lambda r:(-r['passes'],r['worst'],r['mean'],r['id']))
    safe = [r for r in ranks if not r['repeats']]
    chosen = dict(V21=pick(safe),STRICT=pick([r for r in safe if r['penalty']>=400000]),
                  ECON=min(ranks,key=lambda r:r['mean']))
    print(chosen,flush=True)
    frozen = dict(development=DEV,cases=CASES,stats=stats,models={k:GRID[v['id']] for k,v in chosen.items()})
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
