"""Exploratory changes to forecast spread. No modification of the holdout."""
from pathlib import Path
import json
import sys
from v5.audit import write
from v9.model import World,solve,lower_bound
from v9.select import TARGET


def main(folder):
    ref = json.loads((folder/'frozen.json').read_text())['development_mse']
    rows = []
    for pct in (85,88,89,90,91,92,93,94,95,100):
        w = World.fit(spread=pct/100)
        sample = [solve(w,k)[0] for k in (1000,1250,1500,1750,1850,1950,2050,2100,2200,2400,2700,3200)]
        best = min([r for r in sample if r['risk']<=TARGET],key=lambda r:r['model_regret'])
        lo = lower_bound(sample,TARGET)
        status = 'feasible' if best['model_regret']<ref else 'excluded' if lo>=ref else 'unresolved'
        rows.append(dict(spread_pct=pct,reference_dev_mse=ref,lower=lo,upper=best['model_regret'],
                         price=best['price'],risk=best['risk'],status=status))
        print(rows[-1],flush=True)
    write(folder,'spread',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
