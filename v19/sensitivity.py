"""Post-hoc stress test. Hold the base fixed and scale the extra reserve only."""
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from v19.audit import CASES,SEEDS,write


def analyze(trace,ref):
    y,base,q,state = trace.T
    extra = (q-base).astype(int)
    oracle = np.minimum.reduce([a+12*np.maximum(y-a,0) for a in range(66)])
    rows = []
    for cut in range(101):
        # Nearest integer, half up. Relevant until the first protected miss
        # per path. Costs after that miss would require a different state.
        action = base+((100-cut)*extra+50)//100
        fails = ((action<y)&(state>0)).reshape(len(SEEDS),240).any(1).sum()
        cost = action+12*np.maximum(y-action,0)
        regret = (cost-oracle)/np.maximum(1,oracle)
        rows.append(dict(cut=cut,paths_with_repeat=int(fails),
                         cost_delta=cost.mean()-float(ref['cost']) if not fails else '',
                         regret_delta=regret.mean()-float(ref['regret']) if not fails else ''))
        if fails:
            break
    return rows


def main(out):
    with (out/'summary.csv').open() as f:
        stats = {(r['case'],r['method']):r for r in csv.DictReader(f)}
    rows = []
    for c in CASES:
        traces = {'V19':[],'HYBRID':[]}
        with gzip.open(out/c/'daily.csv.gz','rt') as f:
            for row in csv.DictReader(f):
                if row['method'] in traces:
                    traces[row['method']].append([float(row[k]) for k in ('y','base','reserve','remaining')])
        for name,trace in traces.items():
            assert len(trace)==len(SEEDS)*240
            result = analyze(np.array(trace),stats[c,'MSE'])
            if not result[0]['paths_with_repeat']:
                np.testing.assert_allclose(result[0]['cost_delta'],float(stats[c,name]['cost_delta']),atol=1e-10)
            rows.extend(dict(method=name,case=c,**r) for r in result)
    write(out,'sensitivity',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
