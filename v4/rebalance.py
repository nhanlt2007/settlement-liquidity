"""Second-stage, separate evaluation. Lower the base and budget tail probability."""
import json
import sys
import csv
from pathlib import Path
import numpy as np
from v4.model import curves,select
from v4.select import DEV,evaluate

ROOT=Path(__file__).resolve().parents[1]
INITIAL=json.loads((ROOT/'v4/results/frozen.json').read_text())


def caps(params):
    # Screen the predicted chance of a second shortfall separately for each band.
    return params["tail"]*np.exp(params["decay"]*np.linspace(1,-1,5))


def table(loss,prob,params):
    low=select(loss,prob,params['base'])
    # Conservative control for the protected days. If no action satisfies
    # the estimated bound, keep the entire budget. Count every true failure.
    columns=[low]
    for alpha in caps(params):
        needed=np.minimum((prob>alpha).sum(-1),65)
        columns.append(np.maximum(low,needed))
    return np.stack(columns,axis=-1)


def search(folder,out):
    data=[]
    for seed in DEV:
        with np.load(folder/f"dev{seed}.npz") as d:
            data.append((d['log_size'],d['point'],d['cash']))
    y=np.stack([np.maximum(0,c[-240:,0]-c[-240:,1]) for _,_,c in data])
    oracle=np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
    rows=[]
    for w in [.1,.3,.55]:
        print(w,flush=True)
        loss,prob=(np.concatenate(a) for a in zip(*(curves(s,p,INITIAL['prior'],w) for s,p,_ in data)))
        surv=prob.reshape(*y.shape,66)
        for base in [2,4,5,6,7,8,9,10,11,12]:
            q=select(loss,prob,base).reshape(y.shape)
            floor=float(np.mean(np.maximum(0,q-oracle)/np.maximum(1,oracle)))
            for tail in [.00015,.0003,.0005,.0008,.0012,.002,.0035,.005,.008,.012]:
                for decay in [-.5,0,.5,1.]:
                    params=dict(weight=w,base=base,tail=tail,decay=decay)
                    actions=table(loss,prob,params).reshape(*y.shape,6)
                    metrics=evaluate(y,oracle,actions,surv)
                    rows.append(dict(**params,**metrics,floor=floor))
    with (out/'rebalance.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    feasible=[r for r in rows if r["failed"]==0]
    under=[r for r in rows if r["regret"]<INITIAL["dev_mse"]]
    chosen={
        "CAP":min(feasible,key=lambda r:r["regret"]),
        "CAP_SAFE":min((r for r in feasible if r["expected_repeats_2400"]<=.35),key=lambda r:r['regret']),
        "CAP_LOW":min(under,key=lambda r:(r["failed"],r["regret"])),
    }
    print(chosen)
    (out/'caps.json').write_text(json.dumps(chosen,indent=2)+'\n')


if __name__=='__main__':
    search(Path(sys.argv[1]),Path(sys.argv[2]))
