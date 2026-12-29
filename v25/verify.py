"""Independent all-row scalar check, including discrete oracle and error metrics."""
import csv
import gzip
from itertools import islice
from math import ceil,floor,fsum,isclose
from pathlib import Path
import sys
from v25.audit import cohort,CASES


def scalar(y,q):
    # Between adjacent integers the cost decreases up to y, then increases.
    a,b = min(65,floor(y)),min(65,ceil(y))
    opt = min(a+12*max(0,y-a),b+12*max(0,y-b))
    c = q+12*max(0,y-q)
    return c,(c-opt)/max(1,opt)


def verify(out):
    seeds,methods,_ = cohort(out)
    with (out/'summary.csv').open() as f:
        reported = {(r['method'],r['case']):r for r in csv.DictReader(f)}
    for case in CASES:
        totals = {m:[] for m in methods}
        with gzip.open(out/case/'daily.csv.gz','rt') as f:
            stream = csv.reader(f)
            next(stream)
            for seed in seeds:
                for m in methods:
                    path = list(islice(stream,240))
                    assert len(path)==240
                    daily = []
                    for row in path:
                        assert int(row[0])==seed and row[1]==m
                        y,q,p = float(row[3]),int(row[5]),float(row[7])
                        e = p-y
                        daily.append((*scalar(y,q),abs(e),e*e,e,int(y>q),
                                      int(y<=float(row[8])) if row[8] else 0))
                    totals[m].append([fsum(v) for v in zip(*daily)])
            assert next(stream,None) is None
        for m in methods:
            summary = reported[m,case]
            labels = ['cost','regret','mae','mse','bias','daily_violation','aci_coverage']
            for k,v in zip(labels,zip(*totals[m]),strict=True):
                if k=='aci_coverage' and not m.startswith('MSE'):
                    assert summary[k]==''
                    continue
                assert isclose(fsum(v)/len(seeds)/240,float(summary[k]),abs_tol=1e-11,rel_tol=1e-12),(m,case,k)
            assert isclose(float(summary['rmse'])**2,float(summary['mse']),rel_tol=1e-12)
            assert isclose(sum(float(summary[k]) for k in ('base','extra','penalty')),float(summary['cost']))
        print(case,len(methods)*240*len(seeds),'rows verified',flush=True)


if __name__=='__main__':
    verify(Path(sys.argv[1]))
