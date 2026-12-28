"""One locked policy per information budget across every development scenario."""
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v11.model import options
from v12.model import forecast,inputs,reserve
from v12.data import DEV,CASES,scenario

BUDGETS = (12,24,32)
WEIGHTS = (.45,.60,.75,.90,1.,1.15,1.35,1.60)
TAILS = (0.,1e-5,2e-6,5e-7,1e-7,1e-8)


def score(y,table,p):
    n = len(y)
    plans = table.reshape(n,240,30)
    q = np.empty_like(y,dtype=int)
    state = np.zeros(n,dtype=int)
    expected = np.zeros(n)
    for i in range(240):
        q[:,i] = plans[np.arange(n),i,state]
        expected += p[np.arange(n)*240+i,q[:,i]]*(state>0)
        state = np.where(q[:,i]<y[:,i],29,np.maximum(0,state-1))
    misses = np.lib.stride_tricks.sliding_window_view(q<y,30,axis=1).sum(2)
    oracle = (np.arange(66)+12*np.maximum(y[:,:,None]-np.arange(66),0)).min(2)
    regret = (q+12*np.maximum(0,y-q)-oracle)/np.maximum(1,oracle)
    return dict(regret=regret.mean(),failed=int((misses>1).sum()),expected=expected.mean(),
                base=table[:,0].mean(),reserve=q.mean())


def choose(rows):
    candidates = []
    for weight in WEIGHTS:
        for tail in TAILS:
            group = [r for r in rows if r['weight']==weight and r['tail']==tail]
            assert {r['case'] for r in group}==set(CASES)
            if any(r['failed'] or r['expected']>.0005 for r in group):
                continue
            candidates.append(dict(weight=weight,tail=tail,mean=np.mean([r['regret'] for r in group]),
                                   worst=max(r['regret'] for r in group)))
    return min(candidates,key=lambda r:r['mean']+.25*r['worst'])


def main(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    data = []
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as d:
            data.append(dict(d))
    rows,policy = [],{}
    for k in BUDGETS:
        for case in CASES:
            paths = [scenario(d,seed,case) for d,seed in zip(data,DEV,strict=True)]
            y = np.stack([target[-240:] for d,target in paths])
            values = inputs(np.vstack([forecast(d,k)[-240:] for d,_ in paths]))
            cache = options(values,1800)
            for w in WEIGHTS:
                for t in TAILS:
                    table = reserve(values,w,t,cache)
                    rows.append(dict(k=k,case=case,weight=w,tail=t,**score(y,table,values[1])))
            print(k,case,flush=True)
        policy[str(k)] = choose([r for r in rows if r['k']==k])
        print(policy[str(k)],flush=True)
    write(out,'search',rows)
    frozen = dict(development=DEV,cases=CASES,primary=32,policies=policy)
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
