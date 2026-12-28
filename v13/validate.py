"""Paired, prospective test of imperfect information. All methods share realized targets."""
from contextlib import ExitStack
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from ledger import replay
from checks.replicate import Skip
from v3.paths import initialize,CFG
from v11.benchmark import mse,aci
from v11.validate import records,fixed
from v13.data import ROOT,CASES,source,scenario
from v13.model import load,policies,features

TEST = range(131001,131021)


def simulate(seed,frozen):
    days,batches,labels,data = source(seed)
    verified = replay(batches,labels,480,'base',CFG,Skip())[0][True]
    baseline = {}
    for case in CASES:
        d,y = scenario(data,seed,case)
        methods,mean = policies(d,frozen)
        key = y.tobytes()
        if key not in baseline:
            baseline[key] = fixed(mse(days,verified,y))
        methods['MSE'] = baseline[key]
        methods['MSE_INFO'] = fixed(mse(days,verified,y,features(d)))
        methods['POINT_ACI'] = fixed(aci(y,mean))
        info = features(d)
        diagnostics = [dict(case=case,seed=seed,day=days[j],origin=days[j-1],
                            bookings=int(info[j,2]),tranches=int(info[j,4]),
                            estimated_cancel=info[j,6],estimated_revision_var=info[j,7],
                            cluster=info[j,8],offline=int(info[j,9]),
                            actual_cancel=d['cancel'][j],actual_revision_var=d['revision'][j])
                       for j in range(480,720)]
        yield case,records(seed,days,y,methods),diagnostics


def main(out):
    initialize()
    frozen = load()
    assert set(TEST).isdisjoint(frozen['development'])
    assert frozen['cases']=={k:list(v) for k,v in CASES.items()}
    assert (CFG['days'],CFG['window'],CFG['test_days'],CFG['calibration'],CFG['alpha'],
            CFG['transactions_per_day'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'])==(720,30,240,120,.05,96,65,1,12,1)
    paths = list(json.loads((ROOT/'v12/results/test/standard/manifest.json').read_text())['sha256'])
    paths += ['v13/'+f for f in ('PROTOCOL.md','data.py','model.py','cache.py','reference.py',
                                 'search.py','split.py',
                                 'select.py','validate.py','results/frozen.json')]
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
                primary='V13',bookings=12,cases=CASES)
    out.mkdir(parents=True,exist_ok=False)
    with ExitStack() as stack:
        files = {}
        writers = {}
        for case in CASES:
            folder = out/case
            folder.mkdir()
            (folder/'manifest.json').write_text(json.dumps(dict(meta,scenario=case),indent=2)+'\n')
            files[case] = stack.enter_context(gzip.open(folder/'daily.csv.gz','wt',newline=''))
        files['messages'] = stack.enter_context(gzip.open(out/'messages.csv.gz','wt',newline=''))
        for seed in TEST:
            print(seed,flush=True)
            for case,decisions,diagnostics in simulate(seed,frozen):
                for key,rows in [(case,decisions),('messages',diagnostics)]:
                    for row in rows:
                        if key not in writers:
                            writers[key] = csv.DictWriter(files[key],list(row),lineterminator='\n')
                            writers[key].writeheader()
                        writers[key].writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
