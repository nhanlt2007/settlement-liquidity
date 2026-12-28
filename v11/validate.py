"""Pair every policy with its own cash-path baseline. No selection on test rows."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from ledger import cash_target,replay as reconcile
from checks.replicate import Skip
from policy import evaluate
from v3.paths import initialize
from v7.dp import replay
from v10.validate import prepare,tables
from v11.benchmark import mse,aci
from v11.data import ROOT,CFG,sample
from v11.model import conditional,inputs,options,plan,curves

TEST = range(111001,111021)
FROZEN = ROOT/'v11/results/frozen.json'


def name(r):
    return f"S{r['tranches']}_K{r['bookings']}"


def booked_control(frozen):
    eligible = [r for r in frozen['grid'] if not r['tranches'] and r['bookings']>0
                and r['dev_regret']<=(1-frozen['margin'])*frozen['original_mse']]
    return min(eligible,key=lambda r:r['bookings'])


def make_plan(values,r):
    return plan(values[0],*options(values,r['price']),r['weight'])


def fixed(benchmark):
    point,reserve = benchmark
    return np.repeat(reserve.astype(int)[:,None],30,axis=1),point


def records(seed,days,y,methods):
    y = y[-240:]
    oracle = np.min(np.arange(66)+12*np.maximum(y[:,None]-np.arange(66),0),axis=1)
    for method,(table,mean) in methods.items():
        for i,(q,d) in enumerate(replay(table,y)):
            cost = q+12*max(0.,y[i]-q)
            yield dict(method=method,seed=seed,day=days[480+i],origin=days[479+i],
                       point=mean[i],remaining=d,reserve=q,extra=q-int(table[i,0]),
                       **{f'q{k}':int(v) for k,v in enumerate(table[i])},
                       y=y[i],violated=int(y[i]>q),cost=cost,oracle=oracle[i],
                       regret=(cost-oracle[i])/max(1.,oracle[i]))


def simulate(seed,frozen,legacy):
    days,cash,paid,batches,labels,features,orders,gross = sample(seed)
    f,_ = reconcile(batches,labels,480,'base',CFG,Skip())
    orig = cash_target(cash,480,'base')
    alt = cash_target(paid,480,'base')
    baseline = [r for r in evaluate('base',days,f,orig,CFG) if r['method']=='MSE']
    reference = np.array([[r['point'],r['reserve']] for r in baseline]).T
    np.testing.assert_array_equal(reference,mse(days,f[True],orig))
    _,table,point,_ = next(tables(features,*legacy))
    original = dict(MSE=fixed(reference),V10=(table,point))
    scheduled = dict(MSE=fixed(mse(days,f[True],alt)))
    booked = booked_control(frozen)
    for r in frozen['grid']:
        s,k = r['tranches'],r['bookings']
        known = orders[:,:s]
        prefix = gross[:,:k]
        params = conditional(features[:,0],known,prefix,frozen['ratio'])
        values = inputs(tuple(a[-240:] if i!=4 else a for i,a in enumerate(params)))
        data = (make_plan(values,r),values[2])
        scheduled[name(r)] = data
        if s==k==0:
            original['HISTORY'] = make_plan(values,frozen['original']),values[2]
        if r==booked or r==frozen['primary']:
            controls,y = (original,orig) if r==booked else (scheduled,alt)
            if r==booked:
                original['BOOK'] = data
            signals = np.column_stack((prefix.sum(1),np.log(prefix).mean(1)))
            if s:
                signals = np.column_stack((signals,known.sum(1)))
            controls['MSE_INFO'] = fixed(mse(days,f[True],y,signals))
            a,b,c,noise = params[1:5]
            history = curves(a[360:480],b[360:480],c[360:480],noise)[2]
            controls['POINT_ACI'] = fixed(aci(y,np.r_[np.zeros(360),history,values[2]]))
    return records(seed,days,orig,original),records(seed,days,alt,scheduled)


def main(out):
    initialize()
    assert (CFG['days'],CFG['window'],CFG['test_days'],CFG['calibration'],CFG['alpha'],
            CFG['transactions_per_day'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'])==(720,30,240,120,.05,96,65,1,12,1)
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    old = json.loads((ROOT/'v10/results/frozen.json').read_text())
    old['models'] = {'V10':old['models']['V10']}
    legacy = prepare(old)
    paths = list(json.loads((ROOT/'v10/results/test/manifest.json').read_text())['sha256'])
    paths += ['v11/'+f for f in ('PROTOCOL.md','data.py','develop.py','benchmark.py','model.py',
                                 'select.py','validate.py','results/frozen.json')]
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
                primary=name(frozen['primary']),booked=booked_control(frozen)['bookings'])
    out.mkdir(parents=True,exist_ok=False)
    for scenario in ('original','scheduled'):
        (out/scenario).mkdir()
        (out/scenario/'manifest.json').write_text(json.dumps(dict(meta,scenario=scenario),indent=2)+'\n')
    with gzip.open(out/'original/daily.csv.gz','wt',newline='') as a, \
         gzip.open(out/'scheduled/daily.csv.gz','wt',newline='') as b:
        writers = {}
        for seed in TEST:
            print(seed,flush=True)
            for file,rows in zip((a,b),simulate(seed,frozen,legacy),strict=True):
                for row in rows:
                    if file not in writers:
                        writers[file] = csv.DictWriter(file,list(row),lineterminator='\n')
                        writers[file].writeheader()
                    writers[file].writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
