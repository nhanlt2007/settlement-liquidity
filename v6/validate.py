"""Locked comparison on new same-day ledger simulations."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from v3.paths import initialize, build, CFG, ROOT
from v4.model import apply
from v5.forecast import distribution, curves
from v6.select import V5, OLD
from v6.model import plan, reference

TEST = range(61001,61021)
FROZEN = ROOT/'v6/results/frozen.json'


def simulate(seed, frozen):
    days,size,cash,rows = build(seed)
    mse = [r for r in rows if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    np.testing.assert_allclose(y,np.maximum(0,cash[-240:,0]-cash[-240:,1]),atol=1e-9,rtol=0)
    a,b,c,s = distribution(size,V5['parameters'],OLD['mix'])
    loss,prob,mean = curves(a[-240:],b[-240:],c[-240:],s)
    models = frozen['models']
    tables = {m:plan(loss,prob,mean,p) for m,p in models.items()}
    tables['NO_DISCOUNT'] = plan(loss,prob,mean,dict(models['V6'],discount=0.))
    tables['V5'] = reference(loss,prob,mean,OLD)
    tables['BASE'] = np.repeat(tables['V5'][:,:1],6,axis=1)
    tables['MSE'] = np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],6,axis=1)
    for name,table in tables.items():
        for i,(q,rem,extra) in enumerate(apply(table,y)):
            r = mse[i]
            cost = q+12*max(0.,y[i]-q)
            regret = (cost-r['oracle'])/max(1.,r['oracle'])
            if name=='MSE':
                assert abs(regret-r['regret'])<1e-10
            yield dict(method=name,seed=seed,day=r['day'],origin=r['origin'],
                point=r['point'] if name=='MSE' else mean[i],p_low_v5=1-prob[i,5],
                remaining=rem,reserve=q,extra=extra,**{f'q{k}':int(v) for k,v in enumerate(table[i])},
                y=y[i],violated=int(y[i]>q),cost=cost,oracle=r['oracle'],regret=regret)


def main(out):
    initialize()
    assert (CFG['alpha'],CFG['window'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'],CFG['test_days'],CFG['days'],CFG['calibration'])==(.05,30,65,1,12,1,240,720,120)
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    out.mkdir(parents=True,exist_ok=False)
    paths = ['ledger.py','schema.sql','policy.py','adaptive.py','settings.json','checks/replicate.py',
             'v3/paths.py','v4/model.py','v4/select.py','v5/forecast.py','v5/select.py','v5/results/frozen.json',
             'v6/model.py','v6/select.py','v6/validate.py','v6/results/frozen.json','v6/PROTOCOL.md']
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenario='same',
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f:
        writer = None
        for seed in TEST:
            print(seed,flush=True)
            for row in simulate(seed,frozen):
                if writer is None:
                    writer = csv.DictWriter(f,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
