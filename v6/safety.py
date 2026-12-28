"""Independent follow-up after the first V6 cohort. Reuse the original generator."""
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
from v6.validate import FROZEN

TEST = range(62001,62021)


def cap_guard(table,prob,threshold):
    """Smallest grid action with fitted shortage probability <= threshold, or 65."""
    minimum = np.minimum((prob>threshold).sum(1),65)
    protected = np.maximum(table[:,1:],minimum[:,None])
    return np.column_stack((table[:,0],protected))


def simulate(seed, frozen):
    _,size,_,rows = build(seed)
    mse = [r for r in rows if r['method']=='MSE']
    y = np.array([r['y'] for r in mse])
    a,b,c,s = distribution(size,V5['parameters'],OLD['mix'])
    loss,prob,mean = curves(a[-240:],b[-240:],c[-240:],s)
    v6 = plan(loss,prob,mean,frozen['models']['V6'])
    tables = {
        'MSE': np.repeat(np.array([int(r['reserve']) for r in mse])[:,None],6,axis=1),
        'V5': reference(loss,prob,mean,OLD),
        'V6': v6,
        'CAP': cap_guard(v6,prob,.00005),
        'RELAX': cap_guard(v6,prob,.0002),
        'HARD': np.column_stack((v6[:,0],np.full((len(y),5),65))),
    }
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
                y=y[i],violated=int(y[i]>q),cost=cost,oracle=r['oracle'],regret=regret,
                survival=prob[i,q],prior_survival=prob[i,max(0,q-1)])


def main(out):
    initialize()
    prior = json.loads((ROOT/'v6/results/test/manifest.json').read_text())
    assert CFG==prior['cfg'] and set(TEST).isdisjoint(prior['seeds'])
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    out.mkdir(parents=True,exist_ok=False)
    digests = prior['sha256'].copy()
    for p in ['v6/SAFETY.md','v6/safety.py']:
        digests[p] = hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    for p,h in digests.items():
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenario='same',sha256=digests)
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
