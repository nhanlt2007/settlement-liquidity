"""Evaluate the predeclared policies on fresh paths. No model selection here."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from checks.rolling import replay
from v3.paths import build, initialize, CFG, ROOT
from v3.blend import paths, candidate, decide

SEEDS = range(44001,44011)
FROZEN = ROOT/'v3/results/frozen.json'


def benchmark(seed, policies):
    days,log_size,cash,rows=build(seed)
    traces={k:[r for r in rows if r["method"]==k] for k in ("V2","MSE","MSE2")}
    ref=traces["V2"]
    y=np.array([r["y"] for r in ref])
    predictions={k:np.array([r["point"] for r in series]) for k,series in traces.items()}
    forecasts=paths(days,log_size,cash,predictions["V2"],CFG)
    for key,base in (("ROLL","V2"),("MSE_ROLL","MSE"),("MSE2_ROLL","MSE2")):
        traces[key]=replay(traces[base],CFG,"ROLL")
    for name,series in traces.items():
        for row,actual in zip(series,y,strict=True):
            assert row["y"]==actual
        yield from records(seed,name,series,series,forecasts,ref)

    for name,parameters in policies.items():
        data=forecasts.copy()
        if name=="MATCHED":
            data[:,0]=predictions["MSE2"]
        lo,hi=candidate(data,parameters,CFG)
        plans=[dict(reserve=amount,prior_misses=count,base=low,guard=high)
               for (amount,count),low,high in zip(decide(lo,hi,y,CFG),lo,hi,strict=True)]
        yield from records(seed,name,plans,ref,data,ref)


def records(seed,name,plans,source,features,reference):
    prior=[]
    for idx,(plan,day,features_t,ref) in enumerate(zip(plans,source,features,reference,strict=True)):
        assert day['day']==ref['day']
        amount=float(plan['reserve'])
        count=sum(prior)
        if 'prior_misses' in plan:
            assert int(plan['prior_misses'])==count
        actual=ref["y"]
        miss=int(actual>amount)
        cost=CFG["holding"]*amount+CFG["shortage"]*max(0.,actual-amount)
        regret=(cost-ref["oracle"])/max(CFG["holding"]*CFG["step_million"],ref["oracle"])
        if 'regret' in plan:
            assert abs(plan["regret"]-regret)<1e-9
        yield dict(seed=seed,method=name,day=ref["day"],origin=ref["origin"],
                   train_last=ref["train_last"],cal_first=ref["cal_first"],
                   point=features_t[0] if "base" in plan else day['point'],
                   seasonal=features_t[1],sd=features_t[2],skew=features_t[3],
                   base=plan.get("base",""),guard=plan.get("guard",""),
                   prior=count,reserve=amount,y=actual,violated=miss,
                   cost=cost,oracle=ref["oracle"],regret=regret)
        prior=(prior+[miss])[-(CFG['window']-1):]


def main(out):
    initialize()
    params=json.loads(FROZEN.read_text())
    params["MATCHED"]=params["BLEND"]
    out.mkdir(exist_ok=False,parents=True)
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip() if (ROOT/".git").exists() else None
    manifest=dict(seeds=list(SEEDS),cfg=CFG,policies=params,commit=commit,source="synthetic",
                  sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in [FROZEN,ROOT/'settings.json',ROOT/'ledger.py',ROOT/'schema.sql',
                              ROOT/'policy.py',ROOT/'adaptive.py',ROOT/'checks/rolling.py',
                              ROOT/'v3/paths.py',ROOT/'v3/blend.py',ROOT/'v3/validate.py']})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f:
        writer=None
        for seed in SEEDS:
            print(seed,flush=True)
            for row in benchmark(seed,params):
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
