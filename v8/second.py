"""Fixed, independent follow-up. Reuse only the development fits and original generator."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

from v3.paths import initialize, build, CFG, ROOT
from v7.dp import replay,transition,solve
from v8.model import V7,MODEL,signals,calibrated,quantile,limits,project,plans
from v8.constrained import profile,actions,solve_cap
from v8.validate import FROZEN,QUANTILES

TEST = range(82001,82021)


def simulate(seed,params,delta,regular,main):
    _,size,cash,rows = build(seed)
    mse = [r for r in rows if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    np.testing.assert_allclose(y,np.maximum(0,cash[-240:,0]-cash[-240:,1]),atol=1e-9,rtol=0)
    data = signals(size,cash)
    tails = {m:calibrated(data,m) for m in ('raw','global','state')}
    _,joint = transition(data['x'],data['prob'],MODEL)
    tables = {k:actions(data,joint,delta[k],p) for k,p in params.items()}
    p = params['INTEGRATED']
    tables['UNCAL'] = actions(data,joint,delta['INTEGRATED'],dict(p,method='raw'))
    tables['POST'] = actions(data,joint,regular[p['price']],p)
    v7 = plans(data,{main['price']:regular[main['price']]})[main['price']]
    tables['V7'] = v7
    lower,upper,guard = limits(data,main,tails['state'])
    tables['V8'] = project(v7,(lower,upper,guard))
    tables['NO_FLOOR'] = project(v7,(np.zeros_like(lower),upper,guard))
    tables['MSE'] = np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],30,axis=1)
    for name,table in tables.items():
        mode = 'raw' if name in ('MSE','V7','UNCAL') else 'state'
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
            raw_base=v7[i,0],lower=lower[i],upper=upper[i],safe=guard[i],
            **{k:a[i] for k,a in forecasts.items()})


def main(out):
    initialize()
    first = json.loads((ROOT/'v8/results/test/manifest.json').read_text())
    assert first['cfg']==CFG and set(first['seeds']).isdisjoint(TEST)
    params = json.loads((ROOT/'v8/results/second.json').read_text())['models']
    v8 = json.loads(FROZEN.read_text())['models']['V8']
    assert v8['price']==V7['models']['V7']['price']
    prof = profile()
    delta = {k:solve_cap(prof,p) for k,p in params.items()}
    regular = {p:solve(prof[0],p) for p in {v8['price'],params['INTEGRATED']['price']}}
    out.mkdir(parents=True,exist_ok=False)
    digests = first['sha256'].copy()
    for p in ('v8/SECOND.md','v8/results/second.json','v8/constrained.py','v8/second.py'):
        digests[p] = hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    for p,h in digests.items():
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenario='same',sha256=digests)
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f, gzip.open(out/'forecast.csv.gz','wt',newline='') as g:
        files = {'daily':f,'forecast':g}
        writers = {}
        for seed in TEST:
            print(seed,flush=True)
            for kind,row in simulate(seed,params,delta,regular,v8):
                if kind not in writers:
                    writers[kind] = csv.DictWriter(files[kind],list(row),lineterminator='\n')
                    writers[kind].writeheader()
                writers[kind].writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
