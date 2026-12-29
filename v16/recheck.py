"""Regenerate every synthetic path, validate all 30 plan entries and the realized action."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
from itertools import islice
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,source,scenario
from v16.model import load,policies


def regenerate(seed):
    data = source(seed)[3]
    frozen = load()
    rebuilt = {}
    for case in CASES:
        d,y = scenario(data,seed,case)
        rebuilt[case] = (y[-240:],policies(d,frozen))
    return rebuilt


def verify(rows,table,point,y):
    np.testing.assert_allclose([float(r['point']) for r in rows],point,atol=1e-10,rtol=0)
    actual = np.array([int(r['reserve']) for r in rows])
    plan = np.array([[int(r['q'+str(i)]) for i in range(30)] for r in rows])
    np.testing.assert_array_equal(plan,table)
    # Determine protection age directly from previous realized misses.
    misses = np.where(y>actual,np.arange(len(y)),-30)
    last = np.maximum.accumulate(np.r_[-30,misses[:-1]])
    remaining = np.maximum(0,30+last-np.arange(len(y)))
    np.testing.assert_array_equal(actual,table[np.arange(len(y)),remaining])


def main(out):
    count = 0
    seeds = range(161001,161121)
    with ExitStack() as stack,ProcessPoolExecutor(3) as pool:
        streams = {case:csv.DictReader(stack.enter_context(gzip.open(out/case/'daily.csv.gz','rt')))
                   for case in CASES}
        for seed,paths in zip(seeds,pool.map(regenerate,seeds),strict=True):
            for case,(y,models) in paths.items():
                for name in (*models,'MSE','MSE_INFO'):
                    rows = list(islice(streams[case],240))
                    assert len(rows)==240 and all(int(r['seed'])==seed and r['method']==name for r in rows)
                    np.testing.assert_array_equal([float(r['y']) for r in rows],y)
                    if name in models:
                        verify(rows,*models[name],y)
                        count += len(rows)
            print(seed,flush=True)
        assert all(next(stream,None) is None for stream in streams.values())
    assert count==1612800
    print(count,'policy decisions reconstructed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
