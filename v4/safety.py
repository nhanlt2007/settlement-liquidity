"""Independent last check. One additional grid step while the guard is active."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import subprocess
import sys
from itertools import groupby

from v3.paths import ROOT,initialize,CFG
from v4.second import run

SEEDS=range(48001,48011)


def extra_step(series):
    prior=0
    for r in series:
        i=(prior+5)//6
        choices=[int(r["q0"])]+[min(65,int(r[f"q{k}"])+1) for k in range(1,6)]
        amount=choices[i]
        y=r["y"]
        cost=amount+12*max(0,y-amount)
        hit=int(y>amount)
        yield {**r,"method":r["method"]+"_PLUS","remaining":prior,
               **{f"q{j}":v for j,v in enumerate(choices)},
               "reserve":amount,"extra":amount-choices[0],"violated":hit,
               "on_v3":choices[(r["v3_state"]+5)//6],
               "cost":cost,"regret":(cost-r["oracle"])/max(1,r["oracle"])}
        prior=29 if hit else max(0,prior-1)


def main(folder):
    initialize()
    folder.mkdir(exist_ok=False,parents=True)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    files=['v3/results/frozen.json','v4/results/frozen.json','v4/results/caps.json','v4/model.py',
           'v4/rebalance.py','v4/second.py','v4/safety.py','v3/blend.py','v3/paths.py',
           'settings.json','ledger.py','schema.sql','policy.py','adaptive.py']
    meta=dict(source='synthetic',seeds=list(SEEDS),commit=commit,cfg=CFG,sha256={
        p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files})
    (folder/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(folder/'daily.csv.gz','wt',newline='') as f:
        writer=None
        for seed in SEEDS:
            print(seed,flush=True)
            for name,part in groupby(run(seed),lambda row:row['method']):
                data=list(part)
                if writer is None:
                    writer=csv.DictWriter(f,list(data[0]),lineterminator='\n')
                    writer.writeheader()
                writer.writerows(data)
                if name in ('V4','DP','CAP','MIN','CAP_LOW'):
                    writer.writerows(extra_step(data))


if __name__=='__main__':
    main(Path(sys.argv[1]))
