"""Paired cost of losing prospective messages on identical cash paths."""
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from v5.audit import write


def decisions(folder):
    result = defaultdict(dict)
    with gzip.open(folder/'daily.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            key = row['seed'],row['day']
            result[row['method']][key] = tuple(float(row[k]) for k in
                ('y','regret','cost','reserve','violated','remaining'))
    return result


def main(out):
    offline = defaultdict(set)
    with gzip.open(out/'messages.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            if int(row['offline']):
                offline[row['case']].add((row['seed'],row['day']))
    rows = []
    for source,case in [('standard','outage'),('merchant','joint')]:
        ref = decisions(out/source)
        cur = decisions(out/case)
        keys = sorted(ref['MSE'])
        mask = np.array([k in offline[case] and k not in offline[source] for k in keys])
        for method in cur:
            before = np.array([ref[method][k] for k in keys])
            after = np.array([cur[method][k] for k in keys])
            np.testing.assert_array_equal(after[:,0],before[:,0])
            for subset,select in [('interruption',mask),('other',~mask),('all',np.ones_like(mask))]:
                delta = after[select]-before[select]
                rows.append(dict(source=source,case=case,method=method,period=subset,
                    days=int(select.sum()),regret_reference=before[select,1].mean(),
                    regret_interrupted=after[select,1].mean(),delta_regret=delta[:,1].mean(),
                    delta_cost=delta[:,2].mean(),delta_reserve=delta[:,3].mean(),
                    misses_reference=int(before[select,4].sum()),misses_interrupted=int(after[select,4].sum()),
                    changed_state=int(np.sum(delta[:,5]!=0))))
    write(out,'outages',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
