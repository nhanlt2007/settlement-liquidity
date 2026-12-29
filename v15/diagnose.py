"""Accounting identities and sensitivity to the shortage multiplier, fixed decisions."""
import csv
from pathlib import Path
import sys
import numpy as np
from v5.audit import write
from v15.audit import CASES


def main(out):
    results = []
    for case in CASES:
        with (out/case/'summary.csv').open() as f:
            summary = {r['method']:r for r in csv.DictReader(f)}
        for ref in ('MSE','SAFE'):
            def delta(metric):
                return float(summary['V15'][metric])-float(summary[ref][metric])
            dc = delta('cost')
            hold = delta('reserve')
            penalty = dc-hold
            np.testing.assert_allclose(delta('base')+delta('extra'),hold,atol=1e-10)
            results.append(dict(case=case,reference=ref,base=delta('base'),extra=delta('extra'),
                                reserve=hold,shortage_penalty=penalty,cost=dc,regret=delta('regret'),
                                low_demand_regret=delta('low_regret'),
                                break_even=-12*hold/penalty if hold*penalty<0 else ''))
    write(out,'cost_drivers',results)


if __name__=='__main__':
    main(Path(sys.argv[1]))
