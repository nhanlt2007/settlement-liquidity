"""Post-hoc fixed-base reductions. Stop at the first repeat before the state can diverge."""
from pathlib import Path
import csv
import gzip
import sys
import numpy as np
from v5.audit import write
from v18.audit import CASES,SEEDS


def main(out):
    with (out/'summary.csv').open() as f:
        stats = {(r['case'],r['method']):r for r in csv.DictReader(f)}
    rows = []
    for c in CASES:
        ref = stats[c,'MSE']
        with gzip.open(out/c/'daily.csv.gz','rt') as f:
            trace = np.array([[float(r[k]) for k in ('y','base','reserve','remaining')]
                              for r in csv.DictReader(f) if r['method']=='V18'])
        assert len(trace)==len(SEEDS)*240
        y,low,q,state = trace.T
        if np.any((q<y)&(state>0)):
            raise ValueError('Requires a trace with no repeats')
        oracle = np.minimum.reduce([a+12*np.maximum(y-a,0) for a in range(66)])
        # Given an unchanged base, a policy with no repeats has exactly the
        # same protected days. Compute the largest safe uniform integer cut.
        active = (state>0)&(low<y)
        slack = int((q[active]-np.ceil(y[active])).min())
        for cut in range(slack+2):
            action = np.maximum(low,q-cut)
            failed = (action<y)&(state>0)
            # After the first repeat, a fixed-state counterfactual is invalid.
            # Report only the number of paths with at least one repeat.
            paths = int(failed.reshape(len(SEEDS),240).any(1).sum())
            assert (paths==0)==(cut<=slack)
            cost = action+12*np.maximum(0,y-action)
            regret = (cost-oracle)/np.maximum(1,oracle)
            if cut==0:
                np.testing.assert_allclose(cost.mean(),float(stats[c,'V18']['cost']))
            rows.append(dict(case=c,cut=cut,paths_with_repeat=paths,
                             cost_delta=cost.mean()-float(ref['cost']) if not paths else '',
                             regret_delta=regret.mean()-float(ref['regret']) if not paths else ''))
    write(out,'sensitivity',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
