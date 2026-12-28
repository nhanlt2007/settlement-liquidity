"""Locked V8 comparison. No holdout-dependent model or threshold selection."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

from v3.paths import initialize, build, CFG, ROOT
from v6.model import plan
from v7.dp import replay
from v8.model import V7, signals, calibrated, quantile, limits, project, bellman, plans

TEST = range(81001,81021)
FROZEN = ROOT/'v8/results/frozen.json'
V6 = json.loads((ROOT/'v6/results/frozen.json').read_text())['models']['V6']
QUANTILES = (.50,.90,.95,.99)


def policies(frozen):
    params = frozen['models'].copy()
    for name,mode in [('GLOBAL','global'),('RAW','raw')]:
        params[name] = dict(params['V8'],method=mode)
    params['FLAT'] = dict(params['V8'],tilt=0.)
    prices = [p['price'] for p in params.values()]+[V7['models']['V7']['price']]
    return params,bellman(prices)


def simulate(seed,params,dp):
    _,size,cash,rows = build(seed)
    mse = [r for r in rows if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    np.testing.assert_allclose(y,np.maximum(0,cash[-240:,0]-cash[-240:,1]),atol=1e-9,rtol=0)
    data = signals(size,cash)
    raw = plans(data,dp)
    tails = {m:calibrated(data,m) for m in ('raw','state','global')}
    b = {k:limits(data,p,tails[p['method']]) for k,p in params.items()}
    tables = {k:project(raw[p['price']],b[k]) for k,p in params.items()}
    tables['MSE'] = np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],30,axis=1)
    v6 = plan(data['loss'],data['prob'],data['mean'],V6)
    assert np.all(v6[:,1:]==v6[:,1:2])
    tables['V6'] = v6[:,np.r_[0,np.ones(29,dtype=int)]]
    tables['V7'] = raw[V7['models']['V7']['price']]
    base_dp = raw[params['V8']['price']]
    assert np.array_equal(tables['V7'],base_dp)
    base_q = quantile(tails['state'],.02)
    guard_q = quantile(tails['state'],.0002)
    tables['Q_ONLY'] = np.column_stack([base_q]+[guard_q]*29)
    lower,upper,guard = b['V8']
    tables['NO_CAP'] = project(base_dp,(lower,np.full_like(upper,65),guard))
    tables['NO_FLOOR'] = project(base_dp,(np.zeros_like(lower),upper,guard))
    for name,table in tables.items():
        mode = params.get(name,{}).get('method','state' if name in ('NO_CAP','NO_FLOOR','Q_ONLY') else 'raw')
        for i,(q,rem) in enumerate(replay(table,y)):
            r = mse[i]
            cost = q+12*max(0.,y[i]-q)
            regret = (cost-r['oracle'])/max(1.,r['oracle'])
            if name=='MSE':
                assert abs(regret-r['regret'])<1e-10
            yield 'daily',dict(method=name,seed=seed,day=r['day'],origin=r['origin'],
                point=r['point'] if name=='MSE' else data['mean'][i],survival=tails[mode][i,q],
                remaining=rem,reserve=q,extra=q-int(table[i,0]),
                **{f'q{k}':int(v) for k,v in enumerate(table[i])},
                y=y[i],violated=int(y[i]>q),cost=cost,oracle=r['oracle'],regret=regret)
    forecasts = {f'{mode}_{int(p*100)}':quantile(tail,1-p)
                 for mode,tail in tails.items() for p in QUANTILES}
    for i,r in enumerate(mse):
        yield 'forecast',dict(seed=seed,day=r['day'],origin=r['origin'],y=y[i],
            band=data['band'][i],history=data['count'][i],location=data['loc'][i],scale=data['scale'][i],
            raw_base=base_dp[i,0],lower=lower[i],upper=upper[i],safe=guard[i],
            **{k:a[i] for k,a in forecasts.items()})


def main(out):
    initialize()
    assert (CFG['alpha'],CFG['window'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'],CFG['test_days'],CFG['days'],CFG['calibration'])==(.05,30,65,1,12,1,240,720,120)
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    params,dp = policies(frozen)
    out.mkdir(parents=True,exist_ok=False)
    paths = ['ledger.py','schema.sql','policy.py','adaptive.py','settings.json','checks/replicate.py',
             'v3/paths.py','v4/model.py','v4/select.py','v5/forecast.py','v5/select.py','v5/results/frozen.json',
             'v6/model.py','v6/select.py','v6/results/frozen.json','v7/dp.py','v7/results/frozen.json',
             'v8/PROTOCOL.md','v8/model.py','v8/select.py','v8/validate.py','v8/results/frozen.json']
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenario='same',
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f, gzip.open(out/'forecast.csv.gz','wt',newline='') as g:
        files = {'daily':f,'forecast':g}
        writers = {}
        for seed in TEST:
            print(seed,flush=True)
            for kind,row in simulate(seed,params,dp):
                if kind not in writers:
                    writers[kind] = csv.DictWriter(files[kind],list(row),lineterminator='\n')
                    writers[kind].writeheader()
                writers[kind].writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
