"""Regenerate target paths and compare every stored compact policy entry."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import gzip
import csv
import sys
import numpy as np
from v13.data import CASES,source,scenario
from v16.confirm import policies,SEEDS
from v16.audit_confirm import read


def rebuild(seed):
    data = source(seed)[3]
    result = []
    for case in CASES:
        d,y = scenario(data,seed,case)
        models = policies(d)
        columns = []
        for method in ('V15','V16','V16G'):
            a = models[method][0]
            columns.append(a[:,[0,1,10,20]])
        assert (columns[2][:,1:]>=columns[1][:,1:]).all()
        result.append((y[-240:],np.array(columns)))
    return result


def main(out):
    targets,_,_ = read(out)
    with gzip.open(out/'daily.csv.gz','rt') as f,ProcessPoolExecutor(3) as pool:
        log = csv.reader(f)
        next(log)
        for i,paths in enumerate(pool.map(rebuild,SEEDS)):
            for j,(y,plans) in enumerate(paths):
                np.testing.assert_array_equal(y,targets[j,i])
                for _ in range(240):
                    next(log)
                for expected in plans:
                    stored = np.array([next(log)[6:10] for _ in range(240)],int)
                    np.testing.assert_array_equal(expected,stored)
            print(SEEDS[i],flush=True)
        assert next(log,None) is None
    print('691200 plans reconstructed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
