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
from v3.paths import initialize, CFG
from v11.validate import records, fixed
from v13.data import ROOT, CASES, scenario, DEV
from v13.model import features
from v14.model import load, policies
from v14.prepare import TEST


def simulate(seed,frozen,cache):
    with np.load(cache/f'path{seed}.npz') as f:
        data = dict(f)
    days = data.pop('days')
    for case in CASES:
        d,y = scenario(data,seed,case)
        methods = policies(d,frozen)
        for m in ('MSE','MSE_INFO'):
            methods[m] = fixed(data[m+'_'+case])
        info = features(d)
        diagnostics = [dict(case=case,seed=seed,day=days[j],origin=days[j-1],
                            bookings=int(info[j,2]),tranches=int(info[j,4]),
                            estimated_cancel=info[j,6],estimated_revision_var=info[j,7],
                            cluster=info[j,8],offline=int(info[j,9]),
                            actual_cancel=d['cancel'][j],actual_revision_var=d['revision'][j])
                       for j in range(480,720)]
        yield case,records(seed,days,y,methods),diagnostics


def main(out,cache):
    initialize()
    frozen = load()
    assert set(TEST).isdisjoint(frozen['development'])
    assert frozen['cases']=={k:list(v) for k,v in CASES.items()}
    assert (CFG['days'],CFG['window'],CFG['test_days'],CFG['calibration'],CFG['alpha'],
            CFG['transactions_per_day'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'])==(720,30,240,120,.05,96,65,1,12,1)
    paths = list(json.loads((ROOT/'v13/results/test/standard/manifest.json').read_text())['sha256'])
    paths += ['v14/'+f for f in ('PROTOCOL.md','model.py','prepare.py','reference.py',
                                 'search.py','tail.py','select.py','validate.py','results/frozen.json')]
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
                primary='V14',bookings=12,cases=CASES)
    out.mkdir(parents=True,exist_ok=False)
    with ExitStack() as stack:
        files = {}
        writers = {}
        for case in CASES:
            folder = out/case
            folder.mkdir()
            (folder/'manifest.json').write_text(json.dumps(dict(meta,scenario=case),indent=2)+'\n')
            files[case] = stack.enter_context(gzip.open(folder/'daily.csv.gz','wt',compresslevel=3,newline=''))
        files['messages'] = stack.enter_context(gzip.open(out/'messages.csv.gz','wt',compresslevel=3,newline=''))
        for seed in TEST:
            print(seed,flush=True)
            for case,decisions,diagnostics in simulate(seed,frozen,cache):
                for key,rows in [(case,decisions),('messages',diagnostics)]:
                    for row in rows:
                        if key not in writers:
                            writers[key] = csv.DictWriter(files[key],list(row),lineterminator='\n')
                            writers[key].writeheader()
                        writers[key].writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
