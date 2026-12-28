"""Development selection, including a finite grid for information requirements."""
import json
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v9.select import metrics
from v10.select import evaluate
from v11.data import DEV,ROOT,COUNTS
from v11.model import PRICES,WEIGHTS,conditional,inputs,options,plan

LIMIT = .003
MARGIN = .10
GRID = [(s,k) for s in (0,2,3,4) for k in COUNTS]


def choose(rows):
    eligible = [r for r in rows if r['dev_failed']==0 and r['expected_repeats_per_path']<=LIMIT]
    return min(eligible,key=lambda r:(r['dev_regret'],r['forecast_loss']))


def parameters(data,s,k,ratio):
    paths = [conditional(d['features'][:,0],d['orders'][:,:s],d['gross'][:,:k],ratio) for d in data]
    return tuple(np.concatenate([p[i][-240:] for p in paths]) if i!=4 else paths[0][4] for i in range(6))


def search(values,y,s,k):
    loss,p = values[:2]
    rows = []
    for price in PRICES:
        penalty,high = options(values,price)
        for weight in WEIGHTS:
            table = plan(loss,penalty,high,weight)
            rows.append(dict(tranches=s,bookings=k,price=price,weight=weight,
                             **evaluate(table,y,loss,p)))
    return rows


def primary(frontier,mse):
    candidates = [r for r in frontier if r['tranches']==3]
    feasible = [r for r in candidates if r['dev_regret']<=(1-MARGIN)*mse]
    return min(feasible,key=lambda r:r['bookings']) if feasible else min(candidates,key=lambda r:r['dev_regret'])


def main(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    data = []
    for seed in DEV:
        with np.load(folder/f'dev{seed}.npz') as d:
            data.append(dict(d))
    def targets(key):
        cash = np.stack([d[key][-240:] for d in data])
        return np.maximum(0,cash[:,:,0]-cash[:,:,1])/1e6
    y = targets('paid')
    q = np.concatenate([d['mse'] for d in data])
    mse = metrics(np.repeat(q[:,None],30,axis=1),y)
    ratio = float(np.mean([d['features'][:360,8].mean() for d in data]))
    print('new MSE',mse,'ratio',ratio,flush=True)
    rows,frontier = [],[]
    for s,k in GRID:
        values = inputs(parameters(data,s,k,ratio))
        if (s,k)==(0,0):
            original = search(values,targets('cash'),s,k)
            write(out,'original',original)
        results = search(values,y,s,k)
        rows.extend(results)
        best = choose(results)
        frontier.append(best)
        print(s,k,best['price'],best['weight'],best['dev_regret'],flush=True)
    write(out,'search',rows)
    write(out,'frontier',frontier)
    model = primary(frontier,mse['dev_regret'])
    print('V11',model,flush=True)
    original_mse = json.loads((ROOT/'v10/results/frozen.json').read_text())['development_mse']
    frozen = dict(development=DEV,ratio=ratio,original_mse=original_mse,mse=mse,
                  original=choose(original),primary=model,limit=LIMIT,margin=MARGIN,grid=frontier)
    (out/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
