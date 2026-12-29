"""Accounting identities and sensitivity to the shortage multiplier, fixed decisions."""
import csv
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v16.audit import CASES


def main(out):
    results,phases = [],[]
    for case in CASES:
        with (out/case/'summary.csv').open() as f:
            summary = {r['method']:r for r in csv.DictReader(f)}
        with (out/case/'states.csv').open() as f:
            states = list(csv.DictReader(f))
        for method in ('V16','V15','FLAT','CAUTIOUS','BALANCED','ECON'):
            protected = 0
            for lo,hi in ((20,29),(10,19),(1,9)):
                group = [r for r in states if r['method']==method and lo<=int(r['remaining'])<=hi]
                days = sum(int(r['days']) for r in group)
                protected += days
                extra = sum(float(r['extra'])*int(r['days']) for r in group)
                repeats = sum(int(r['misses']) for r in group)
                phases.append(dict(case=case,method=method,min_remaining=lo,max_remaining=hi,
                                   days=days,repeats=repeats,extra_per_active_day=extra/days if days else 0.,
                                   contribution_per_test_day=extra/int(summary[method]['days'])))
            assert protected==int(summary[method]['protected'])
            np.testing.assert_allclose(sum(r['contribution_per_test_day'] for r in phases[-3:]),
                                       float(summary[method]['extra']),atol=1e-10)
        for ref in ('MSE','V15','FLAT'):
            def delta(metric):
                return float(summary['V16'][metric])-float(summary[ref][metric])
            dc = delta('cost')
            hold = delta('reserve')
            penalty = dc-hold
            np.testing.assert_allclose(delta('base')+delta('extra'),hold,atol=1e-10)
            results.append(dict(case=case,reference=ref,base=delta('base'),extra=delta('extra'),
                                reserve=hold,shortage_penalty=penalty,cost=dc,regret=delta('regret'),
                                low_demand_regret=delta('low_regret'),
                                break_even=-12*hold/penalty if hold*penalty<0 else ''))
    write(out,'cost_drivers',results)
    write(out,'guard_phases',phases)


if __name__=='__main__':
    main(Path(sys.argv[1]))
