"""Tighten admissible actions only on development and re-solve both stages."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES
from v5.audit import write
from v21.model import bellman, simulate, BASE, GUARD, GROUPS
from v21.search import benchmark

CANDIDATES = [dict(beta=b,penalty=l,cap=c) for b in (0,.08,.2,.35,.5)
              for l in (4000,16000,40000) for c in (6e-6,1.3e-5,2e-5)]


def score(job):
    folder,c,ref = job
    tables = np.load(folder/'trial.npy')
    with np.load(folder/f'plan_{c}.npz') as f:
        group,options,y = f['group'],f['q'],f['y']
    p = np.load(folder/f'{c}.npz')['p']
    oracle = np.minimum.reduce([a+12*np.maximum(0,y-a) for a in range(66)])
    limits = np.full((len(tables),GROUPS,3),len(GUARD)-1,int)
    sums = np.zeros((4,len(tables)))
    row = np.arange(len(y))[:,None]*240
    for t,q,n in simulate(y,group,options,tables):
        z = y[:,t,None]
        cost = q+12*np.maximum(z-q,0)
        v = oracle[:,t,None]
        repeat = (z>q)&(n>0)
        sums += np.array([a.sum(0) for a in (cost,(cost-v)/np.maximum(1,v),
                                              repeat,(n>0)*p[row+t,q])])
        i,j = np.nonzero(repeat)
        r = row[i,0]+t
        safe = (options[r,len(BASE):]>=y[i,t,None]).sum(1)-1
        np.minimum.at(limits,(j,group[r],(n[i,j]-1)//10),safe)
    return [dict(case=c,id=i,cost=cost/y.size,regret=regret/y.size,dc=cost/y.size/ref['cost']-1,
                 dr=regret/y.size/ref['regret']-1,repeats=int(repeats),risk=risk)
            for i,(cost,regret,repeats,risk) in enumerate(sums.T)],limits


def main(folder,out):
    frozen = json.loads((out/'frozen.json').read_text())
    refs = benchmark()
    specs = []
    for spec in CANDIDATES:
        limits = np.full((GROUPS,3),GUARD.index(spec['cap']))
        limits[np.isin(np.arange(GROUPS)//4,[3,5]),:] = np.minimum(limits[np.isin(np.arange(GROUPS)//4,[3,5]),:],GUARD.index(6e-6))
        specs.append(dict(beta=spec['beta'],penalty=spec['penalty'],limits=limits.tolist()))
    history = []
    with ProcessPoolExecutor(3) as pool:
        for step in range(6):
            tables = np.stack([bellman(frozen['stats'],**r)[0] for r in specs])
            np.save(folder/'trial.npy',tables)
            rows,bounds = zip(*pool.map(score,[(folder,c,refs[c]) for c in CASES]))
            trials = []
            for i,trial in enumerate(zip(*rows)):
                worst = [max(r['dc'],r['dr']) for r in trial]
                trials.append(dict(step=step,id=i,**CANDIDATES[i],passes=sum(v<0 for v in worst),
                                   repeats=sum(r['repeats'] for r in trial),worst=max(worst),
                                   mean=float(np.mean(worst)),risk=sum(r['risk'] for r in trial)))
            history.extend(trials)
            print(step,sum(t['repeats'] for t in trials),flush=True)
            if not any(t['repeats'] for t in trials) or step==5:
                break
            for r,b in zip(specs,np.minimum.reduce(bounds)):
                r['limits'] = np.minimum(r['limits'],np.maximum(b,0)).tolist()
    write(out,'iterations',history)
    write(out,'refined',sum(rows,[]))
    safe = [t for t in trials if not t['repeats'] and t['risk']<=4.5]
    best = min(safe,key=lambda t:(-t['passes'],t['worst'],t['mean'],t['id']))
    print(best)
    frozen['models'] = {'V21':specs[best['id']],'RAW':frozen['models']['V21'],
                        'STRICT':frozen['models']['STRICT'],'ECON':frozen['models']['ECON']}
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
