"""Descriptive only. Aggregate unchanged models across all three cohorts."""
from pathlib import Path
import csv
import sys


def main(folder):
    rows=[]
    names=('V3','V4','MSE','MSE2','V2','DP','MIN','ADAPT')
    for stage in ('test','second','safety'):
        with (folder/stage/'by_seed.csv').open() as f:
            rows.extend(csv.DictReader(f))
    totals=[]
    for m in names:
        values=[r for r in rows if r['method']==m]
        assert len(values)==len({r["seed"] for r in values})==30
        def total(k):
            return sum(float(r[k]) for r in values)
        guarded=int(total('guarded'))
        totals.append(dict(method=m,seeds=len(values),days=7200,regret=total('regret')/30,
            cost=total('cost')/30,misses=int(total('misses')),failed=int(total('failed')),
            passed=6330-int(total('failed')),max_misses=max(int(r['worst']) for r in values),
            guard_days=guarded if m not in ('MSE','MSE2','V2') else '',
            premium=total('extra')/guarded if m not in ('MSE','MSE2','V2') else '',
            premium_daily=total('extra')/7200,guard_v3_dates=total('on_v3')/total('v3_days'),
            hindsight_floor=total('floor')/30))
    with (folder/'overview.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,list(totals[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(totals)


if __name__=='__main__':
    main(Path(sys.argv[1]))
