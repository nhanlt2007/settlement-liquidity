"""Equally weighted scenario averages, with paired resampling by base path."""
import csv
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v15.audit import CASES, METHODS


def main(out):
    data = {}
    for case in CASES:
        with (out/case/'by_seed.csv').open() as f:
            for r in csv.DictReader(f):
                data[case,r['method'],int(r['seed'])] = r
    draws = np.random.default_rng(151234).integers(0,100,(10000,100))
    def matrix(method,metric):
        return np.array([[float(data[c,method,s][metric]) for s in range(151001,151101)]
                         for c in CASES])
    rows = []
    for method in METHODS:
        row = dict(method=method)
        for metric in ('regret','cost'):
            series = matrix(method,metric).mean(0)
            ref = matrix('MSE',metric).mean(0)
            diff = series-ref
            row[metric] = series.mean()
            row[metric+'_change'] = series.mean()/ref.mean()-1
            row[metric+'_delta'] = diff.mean()
            row[metric+'_low'],row[metric+'_high'] = np.quantile(diff[draws].mean(1),[.025,.975])
        for metric in ('windows','failed','repeats'):
            row[metric] = int(matrix(method,metric).sum())
        row['worst_rate'] = matrix(method,'worst_rate').max()
        rows.append(row)
    write(out,'pooled',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
