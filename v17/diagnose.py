"""Post-hoc attribution only. Compare decisions at the actual V17 state."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import gzip
import sys
import numpy as np
from v13.data import source,scenario,CASES
from v17.model import load,inputs_for,safety_floor,options,step
from v17.validate import TEST
from v5.audit import write


def curves(seed):
    data = source(seed)[3]
    frozen = load()
    r = frozen['models']['V17']
    result = {}
    for case in CASES:
        d,_ = scenario(data,seed,case)
        (_,p,mean,_),ctx = inputs_for(d)
        choices,w,_ = options(p,mean,ctx,frozen['scale'],r)
        result[case] = choices,w,safety_floor(p,r)
    return result


def main(out):
    r = load()['models']['V17']
    data = {case:{} for case in CASES}
    for c in CASES:
        with gzip.open(out/c/'daily.csv.gz','rt') as f:
            for row in csv.DictReader(f):
                if row['method']=='V17' and int(row['remaining']):
                    data[c].setdefault(int(row['seed']),[]).append(
                        [int(row[k]) for k in ('t','base','reserve','remaining','bank','debit')])
    totals = {c:np.zeros((2,6),int) for c in CASES}
    with ProcessPoolExecutor(3) as pool:
        for seed,paths in zip(TEST,pool.map(curves,TEST),strict=True):
            for case,(choices,w,floor) in paths.items():
                if seed not in data[case]:
                    continue
                t,low,q,n,bank,debit = np.array(data[case][seed]).T
                guard,spent = step(choices[t],w[t],n,bank,r['tilt'],r['cap'])
                np.testing.assert_array_equal(spent,debit)
                plain = np.maximum(low,guard)
                late = n<=r['cap']
                fixed = np.maximum(low,floor[t,late.astype(int)])
                np.testing.assert_array_equal(np.maximum(plain,fixed),q)
                for i,mask in enumerate((~late,late)):
                    totals[case][i] += [mask.sum(),(q-low)[mask].sum(),(q>plain)[mask].sum(),
                                        (q-plain)[mask].sum(),(q>fixed)[mask].sum(),(q-fixed)[mask].sum()]
    rows = []
    for c in CASES:
        for phase,values in zip(['1-24','25-29'],totals[c],strict=True):
            rows.append(dict(case=c,phase=phase,**dict(zip(
                'days extra floor_raises floor_increment dp_raises dp_increment'.split(),values,strict=True))))
    write(out,'attribution',rows)
    print('days extra floor_raises floor_increment dp_raises dp_increment',sum(totals.values()))


if __name__=='__main__':
    main(Path(sys.argv[1]))
