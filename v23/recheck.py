"""Replay non-network policies from regenerated inputs, check every logged label."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
from itertools import islice
from pathlib import Path
import sys
import numpy as np
from v13.data import CASES,source,scenario
from v23.validate import FIELDS
from v23.model import predict
from v23.audit import cohort


def regenerate(seed):
    data = source(seed)[3]
    results = {}
    for case in CASES:
        d,y = scenario(data,seed,case)
        results[case] = (y[-240:],list(predict(d,y[-240:])))
        if 232001 <= seed <= 232200:
            from v23.direct import decision
            results[case][1].append(decision(d,y[-240:]))
    return results


def main(out):
    seeds,methods,_ = cohort(out)
    count = 0
    with ExitStack() as stack,ProcessPoolExecutor(3) as pool:
        streams = {c:csv.reader(stack.enter_context(gzip.open(out/c/'daily.csv.gz','rt'))) for c in CASES}
        for stream in streams.values():
            assert next(stream)==FIELDS
        for seed,paths in zip(seeds,pool.map(regenerate,seeds),strict=True):
            for case,(y,models) in paths.items():
                for m in methods:
                    rows = list(islice(streams[case],240))
                    assert len(rows)==240 and all(int(r[0])==seed and r[1]==m for r in rows)
                    values = np.array([r[2:8] for r in rows],float).T
                    np.testing.assert_array_equal(values[0],np.arange(240))
                    np.testing.assert_array_equal(values[1],y)
                    if m.startswith('MSE'):
                        continue
                    name,low,q,n,p = models.pop(0)
                    assert m==name
                    np.testing.assert_array_equal(values[2:5],[low,q,n])
                    np.testing.assert_allclose(values[5],p,atol=1e-10,rtol=0)
                    count += len(q)
                assert not models
            print(seed,flush=True)
        assert all(next(stream,None) is None for stream in streams.values())
    assert count==len(seeds)*len(CASES)*240*(len(methods)-2)
    print(count,'policy decisions reconstructed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
