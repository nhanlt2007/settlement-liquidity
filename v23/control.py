"""Compare the instrumented baseline with the complete original evaluator."""
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from v13.data import source,scenario,CASES
from v3.paths import initialize,CFG
from ledger import replay
from policy import evaluate
from checks.replicate import Skip
from v23.audit import cohort


def main(out):
    initialize()
    seed = cohort(out)[0][0]
    days,batches,labels,data = source(seed)
    x = replay(batches,labels,480,'base',CFG,Skip())[0]
    for case in CASES:
        _,y = scenario(data,seed,case)
        rows = [r for r in evaluate('base',days,x,y,CFG) if r['method']=='MSE']
        with gzip.open(out/case/'daily.csv.gz','rt') as f:
            audit = [r for r in csv.DictReader(f) if r['seed']==str(seed) and r['method']=='MSE']
        assert len(audit)==len(rows)==240
        for k in ('reserve','point','upper','y'):
            np.testing.assert_allclose([float(r[k]) for r in rows],[float(r[k]) for r in audit],
                                       atol=1e-10,rtol=0.)
        print(case,len(audit),'OK',flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
