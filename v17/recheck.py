"""Regenerate holdout inputs from scratch and replay each non-MSE decision."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
from itertools import islice
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,source,scenario
from v17.validate import TEST,FIELDS
from v17.model import load,predict


def regenerate(seed):
    data = source(seed)[3]
    frozen = load()
    for_case = {}
    for case in CASES:
        d,y = scenario(data,seed,case)
        for_case[case] = (y[-240:],list(predict(d,y[-240:],frozen)))
    return for_case


def main(out):
    count = 0
    with ExitStack() as stack,ProcessPoolExecutor(3) as pool:
        streams = {case:csv.reader(stack.enter_context(gzip.open(out/case/'daily.csv.gz','rt')))
                   for case in CASES}
        for stream in streams.values():
            assert next(stream)==FIELDS
        for seed,paths in zip(TEST,pool.map(regenerate,TEST),strict=True):
            for case,(y,models) in paths.items():
                for name,low,q,diag in [('MSE',None,None,None),*models]:
                    rows = list(islice(streams[case],240))
                    assert len(rows)==240 and all(int(r[0])==seed and r[1]==name for r in rows)
                    values = np.array([r[2:] for r in rows],float).T
                    np.testing.assert_array_equal(values[0],np.arange(240))
                    np.testing.assert_array_equal(values[1],y)
                    if q is None:
                        continue
                    np.testing.assert_array_equal(values[2:4],[low,q])
                    if diag is not None:
                        state,bank,debit,risk = diag
                        np.testing.assert_array_equal(values[4:7],[state,bank,debit])
                        np.testing.assert_allclose(values[7],np.where(state,risk,0.),atol=1e-12,rtol=0)
                    count += len(q)
            print(seed,flush=True)
        assert all(next(stream,None) is None for stream in streams.values())
    assert count==2304000
    print(count,'policy decisions reconstructed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
